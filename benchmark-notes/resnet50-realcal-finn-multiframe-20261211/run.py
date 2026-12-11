from pathlib import Path
import json,time,os,traceback,hashlib,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.streamline.reorder import MoveLinearPastFork
from finn.transformation.streamline import Streamline
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_fork_multiframe_20261211';p.mkdir(exist_ok=True)
prev=root/'fork_rewrite_multiframe_20261211'
out=p/'result.json'
d={'state':'loading','scope':'One-image-calibrated 8-bit ResNet50 QONNX, fork rewrite and three image inputs; CPU only','limitations':['calibration uses augmentations of bus.jpg; bus is not held out','two arbitrary photographs and one satellite ROI, not dataset accuracy','no full FINN hardware conversion or FPGA inference','three inputs cannot prove general equivalence'],'cases':[]}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,out)
def counts(m):
 x=[str(m.get_tensor_datatype(n.input[0])) for n in m.graph.node if n.op_type in ('MatMul','Im2Col')]
 return {'integer':sum('INT' in y for y in x),'float32':sum(y=='FLOAT32' for y in x),'total':len(x)}
save()
try:
 f=root/'quant8_realcal_build/intermediate_models/step_streamline.onnx'
 d['input_model_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
 m=ModelWrapper(str(f));d['before']=counts(m);d['state']='rewriting';save();t=time.monotonic()
 n=m.transform(MoveLinearPastFork());n=n.transform(Streamline());n.save(str(p/'fork_rewrite.onnx'))
 d.update(rewrite_wall_seconds=time.monotonic()-t,after=counts(n),rewritten_model_sha256=hashlib.sha256((p/'fork_rewrite.onnx').read_bytes()).hexdigest())
 save()
 a=ModelWrapper(str(f));b=ModelWrapper(str(p/'fork_rewrite.onnx'))
 x=np.load(prev/'inputs.npz')['x'];meta=json.loads((prev/'inputs.json').read_text());fp=json.loads((prev/'fp32_top1_comparison.json').read_text());assert len(x)==len(fp['cases'])==3
 for i,name in enumerate(meta['names']):
  d.update(state='validating',case=name);save();vals=[]
  for model in (a,b):
   t=time.monotonic();z=execute_onnx(model,{model.graph.input[0].name:x[i:i+1]})[model.graph.output[0].name];vals.append((np.asarray(z).copy(),time.monotonic()-t))
  u,v=vals[0][0],vals[1][0];assert u.shape==v.shape and np.isfinite(u).all() and np.isfinite(v).all()
  assert fp['cases'][i]['input_sha256']==meta['input_sha256'][i]
  d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][i],'outputs':int(u.size),'exact_matches':int(np.count_nonzero(u==v)),'max_abs_error':float(np.abs(u-v).max()),'fp32_top1':fp['cases'][i]['fp32_top1'],'calibrated_top1':int(u.argmax()),'rewritten_top1':int(v.argmax()),'baseline_seconds':vals[0][1],'rewrite_seconds':vals[1][1]});save()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
