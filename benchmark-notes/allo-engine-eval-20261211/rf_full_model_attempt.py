from pathlib import Path
import time,json,datetime,hashlib,traceback,os
base=Path('/workspace')
p=base/'engines/allo-rf-eval-20261211';p.mkdir(exist_ok=True)
d={'state':'starting','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Allo PyTorch frontend attempt using same trained SmallRFResNet FP32 model and 220 existing held-out inputs','stages':[],'limits':['FP32 model, not bit-identical to the quantized FINN/RTL board implementation','CPU LLVM or generated HLS C++ is not FPGA latency or resource use','PyTorch and Allo version compatibility must be established','shared host, no power measurement','agent development start was not recorded']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def stage(name,func):
 d['state']=name;save();t=time.monotonic()
 try:
  value=func();d['stages'].append({'name':name,'status':'completed','seconds':time.monotonic()-t});save();return value
 except BaseException as e:
  d['stages'].append({'name':name,'status':'failed','seconds':time.monotonic()-t,'error':repr(e),'traceback':traceback.format_exc()});save();return None
t=time.monotonic();save()
try:
 def imports():
  import numpy as np
  import torch
  import allo
  return np,torch,allo
 pkg=stage('imports',imports)
 if pkg is None:raise RuntimeError('Required imports unavailable')
 np,torch,allo=pkg
 torch.set_num_threads(1)
 from torch import nn
 class Residual(nn.Module):
  def __init__(self):
   super().__init__();self.conv1=nn.Conv1d(8,8,3,padding=1);self.conv2=nn.Conv1d(8,8,3,padding=1)
  def forward(self,x):return torch.relu(self.conv2(torch.relu(self.conv1(x)))+x)
 class SmallRFResNet(nn.Module):
  def __init__(self):
   super().__init__();self.head=nn.Conv1d(2,8,3,padding=1);self.res1=Residual();self.res2=Residual();self.fc=nn.Linear(8,11)
  def forward(self,x):
   x=torch.relu(self.head(x));x=self.res1(x);x=self.res2(x);return self.fc(x.mean(dim=2))
 model=SmallRFResNet().eval()
 weight=base/'rf/small_rf_resnet.pt'
 d['weights_sha256']=hashlib.sha256(weight.read_bytes()).hexdigest()
 model.load_state_dict(torch.load(weight,map_location='cpu',weights_only=True))
 data=np.load(base/'rf/heldout220.npz');x=np.asarray(data['x'],dtype=np.float32);labels=np.asarray(data['y']);assert x.shape==(220,2,128)
 d['input_sha256']=hashlib.sha256(x.tobytes()).hexdigest();d['torch_version']=torch.__version__
 def cpu():
  with torch.no_grad():return np.concatenate([model(torch.from_numpy(x[k:k+1])).numpy() for k in range(len(x))])
 ref=stage('pytorch_reference_220',cpu)
 if ref is None:raise RuntimeError('FP32 reference failed')
 d['fp32_accuracy']=float(np.mean(ref.argmax(axis=1)==labels));d['fp32_output_sha256']=hashlib.sha256(ref.tobytes()).hexdigest();save()
 example=[torch.from_numpy(x[0:1])]
 llvm=stage('allo_frontend_llvm_build',lambda:allo.frontend.from_pytorch(model,example_inputs=example))
 if llvm is not None:
  def evaluate():
   out=np.concatenate([np.asarray(llvm(x[k:k+1])).reshape(1,11) for k in range(len(x))])
   assert np.isfinite(out).all()
   return out
  y=stage('allo_llvm_evaluate_220',evaluate)
  if y is not None:
   diff=np.abs(y-ref)
   d['llvm_comparison']={'samples':len(x),'elements':int(y.size),'top1_agreement':int(np.sum(y.argmax(axis=1)==ref.argmax(axis=1))),'max_abs_error':float(diff.max()),'mean_abs_error':float(diff.mean())}
   np.savez_compressed(p/'outputs.npz',fp32=ref,allo=y)
   save()
 hls=stage('allo_frontend_vhls_codegen',lambda:allo.frontend.from_pytorch(model,example_inputs=example,target='vhls'))
 if hls is not None:
  code=hls.hls_code
  assert isinstance(code,str) and len(code)>0
  (p/'generated.cpp').write_text(code)
  d['generated_cpp_sha256']=hashlib.sha256(code.encode()).hexdigest();d['generated_cpp_bytes']=len(code);save()
 d['state']='completed' if all(x['status']=='completed' for x in d['stages']) else 'completed_with_failures'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
