from pathlib import Path
import os,time,json,traceback,hashlib,datetime
import numpy as np
import torch
from torch import nn
from torchvision.models import resnet50
import brevitas.nn as qnn
from brevitas.quant import Int8WeightPerChannelFloat
from brevitas.export import export_qonnx
from brevitas.graph.calibrate import calibration_mode
base=Path('/home/user/ai-toolchain-benchmark-20261208')
root=base/'resnet50_comparison';p=root/'finn/quant4mixedpc_coco32cal_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'Brevitas per-channel ResNet50 first/final 8-bit weights and internal 4-bit weights with 8-bit activations on the same 32 calibration and 32 evaluation images as Vitis AI','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'calibration':[],'evaluation':[],'limits':['CPU fake quantization, not generated FINN hardware or FPGA execution','32 COCO128 evaluation images have no ImageNet labels; agreement is not accuracy','direct resize 224x224; calibration data are disjoint same-domain COCO images','Brevitas quantization remains different from Vitis AI despite matched calibration inputs','shared host, capped virtual memory']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t0=time.monotonic();save()
try:
 inputs=root/'vitis_ai_realcal32_20261211'
 meta=json.loads((inputs/'inputs.json').read_text());x=np.load(inputs/'inputs.npz')['x']
 assert meta['state']=='completed' and x.shape==(64,3,224,224)
 for i in range(64):assert hashlib.sha256(x[i:i+1].tobytes()).hexdigest()==meta['cases'][i]['input_sha256']
 checkpoint=base.parent/'.cache/torch/hub/checkpoints/resnet50-11ad3fa6.pth'
 d['checkpoint_sha256']=hashlib.sha256(checkpoint.read_bytes()).hexdigest()
 torch.set_num_threads(1);weights=torch.load(str(checkpoint),map_location='cpu',weights_only=True)
 ref=resnet50(weights=None).eval();ref.load_state_dict(weights)
 model=resnet50(weights=None).eval();model.load_state_dict(weights)
 def rewrite(parent):
  for name,child in list(parent.named_children()):
   if isinstance(child,nn.Conv2d):
    q=qnn.QuantConv2d(child.in_channels,child.out_channels,child.kernel_size,stride=child.stride,padding=child.padding,dilation=child.dilation,groups=child.groups,bias=child.bias is not None,weight_quant=Int8WeightPerChannelFloat,weight_bit_width=(8 if parent is model and name=='conv1' else 4))
    with torch.no_grad():
     q.weight.copy_(child.weight)
     if child.bias is not None:q.bias.copy_(child.bias)
    setattr(parent,name,q)
   elif isinstance(child,nn.Linear):
    q=qnn.QuantLinear(child.in_features,child.out_features,bias=child.bias is not None,weight_quant=Int8WeightPerChannelFloat,weight_bit_width=8)
    with torch.no_grad():
     q.weight.copy_(child.weight)
     if child.bias is not None:q.bias.copy_(child.bias)
    setattr(parent,name,q)
   elif isinstance(child,nn.ReLU):setattr(parent,name,qnn.QuantReLU(bit_width=8))
   else:rewrite(child)
 rewrite(model)
 class InputQuantModel(nn.Module):
  def __init__(self,net):super().__init__();self.i=qnn.QuantIdentity(bit_width=8);self.net=net
  def forward(self,z):return self.net(self.i(z))
 model=InputQuantModel(model).eval()
 d['state']='calibrating';save();tcal=time.monotonic()
 with torch.no_grad():
  with calibration_mode(model):
   for i in range(32,64):
    d['current']=meta['cases'][i]['name'];save();t=time.monotonic();y=model(torch.from_numpy(x[i:i+1]));assert torch.isfinite(y).all()
    d['calibration'].append({'name':meta['cases'][i]['name'],'input_sha256':meta['cases'][i]['input_sha256'],'seconds':time.monotonic()-t});save()
 d['calibration_seconds']=time.monotonic()-tcal;ys=[];refs=[]
 with torch.no_grad():
  for i in range(32):
   d.update(state='evaluating',current=meta['cases'][i]['name']);save();z=torch.from_numpy(x[i:i+1])
   t=time.monotonic();a=ref(z).cpu().numpy();refsec=time.monotonic()-t
   t=time.monotonic();b=model(z).cpu().numpy();qsec=time.monotonic()-t
   assert a.size==b.size==1000 and np.isfinite(a).all() and np.isfinite(b).all()
   delta=np.abs(a-b);top=int(a.argmax())
   d['evaluation'].append({'name':meta['cases'][i]['name'],'input_sha256':meta['cases'][i]['input_sha256'],'fp32_torch_top1':top,'fp32_onnx_top1':meta['cases'][i]['fp32_top1'],'fp32_engines_agree':top==meta['cases'][i]['fp32_top1'],'brevitas_top1':int(b.argmax()),'same_top1':top==int(b.argmax()),'max_abs_error':float(delta.max()),'mean_abs_error':float(delta.mean()),'fp32_seconds':refsec,'brevitas_seconds':qsec});ys.append(b);refs.append(a);save()
 np.savez_compressed(p/'outputs.npz',brevitas=np.concatenate(ys),fp32=np.concatenate(refs))
 d['summary']={'evaluated':32,'brevitas_eq_fp32':sum(z['same_top1'] for z in d['evaluation']),'fp32_engines_agree':sum(z['fp32_engines_agree'] for z in d['evaluation']),'max_abs_error':max(z['max_abs_error'] for z in d['evaluation'])}
 d['state']='exporting_qonnx';save();t=time.monotonic();export_qonnx(model,torch.from_numpy(x[0:1]),export_path=str(p/'resnet50_qonnx.onnx'))
 d['export_seconds']=time.monotonic()-t;d['qonnx_sha256']=hashlib.sha256((p/'resnet50_qonnx.onnx').read_bytes()).hexdigest();d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
