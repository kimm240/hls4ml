from pathlib import Path
import json,time,os,traceback,hashlib,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.streamline.reorder import MoveLinearPastFork
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_fork_stages_20261211';p.mkdir(exist_ok=True);base=root/'quant8_realcal_build/intermediate_models/step_streamline.onnx';final=root/'realcal_fork_multiframe_20261211/fork_rewrite.onnx';inputs=root/'fork_rewrite_multiframe_20261211'
d={'state':'loading','scope':'Isolate MoveLinearPastFork and subsequent Streamline output differences on two real inputs of calibrated ResNet50 QONNX','limitations':['two selected inputs; not complete semantic proof','zidane and satellite were not used for one-image bus calibration','satellite image out of ImageNet domain','CPU QONNX, no FPGA inference'],'cases':[]}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
save()
try:
 m=ModelWrapper(str(base));d['state']='fork_transform';save();t=time.monotonic();m=m.transform(MoveLinearPastFork());m.save(str(p/'fork_only.onnx'))
 d.update(fork_transform_seconds=time.monotonic()-t,fork_only_sha256=hashlib.sha256((p/'fork_only.onnx').read_bytes()).hexdigest())
 models=[ModelWrapper(str(f)) for f in (base,p/'fork_only.onnx',final)]
 x=np.load(inputs/'inputs.npz')['x'];meta=json.loads((inputs/'inputs.json').read_text())
 for idx in [1,2]:
  name=meta['names'][idx];d.update(state='running',case=name);save();ys=[];dur=[]
  for model in models:
   t=time.monotonic();y=execute_onnx(model,{model.graph.input[0].name:x[idx:idx+1]})[model.graph.output[0].name]
   y=np.asarray(y).copy();assert y.size==1000 and np.isfinite(y).all();ys.append(y);dur.append(time.monotonic()-t)
  def compare(a,b):
   diff=np.abs(a-b)
   return {'exact_matches':int(np.count_nonzero(a==b)),'max_abs_error':float(diff.max()),'mean_abs_error':float(diff.mean()),'allclose_1e_3':bool(np.allclose(a,b,rtol=1e-3,atol=1e-3)),'top1_a':int(a.argmax()),'top1_b':int(b.argmax())}
  d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][idx],'baseline_vs_fork':compare(ys[0],ys[1]),'fork_vs_final':compare(ys[1],ys[2]),'baseline_vs_final':compare(ys[0],ys[2]),'wall_seconds':dur});save()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
