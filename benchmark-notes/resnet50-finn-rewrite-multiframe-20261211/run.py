from pathlib import Path
import json,hashlib,os,time,traceback,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'fork_rewrite_multiframe_20261211';out=p/'result.json'
d={'state':'loading','scope':'ResNet-50 streamlined QONNX vs fork-rewritten QONNX on three real-image inputs, native CPU only','limitations':['same pretrained model and 8-bit quantized graph, no independent FPGA execution','two example photos plus one exploratory satellite ROI, not dataset accuracy','bit-exact selected outputs do not prove equivalence for all inputs','does not imply full FINN conversion succeeds'],'cases':[]}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,out)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
save()
try:
 a_path=root/'quant8_build/intermediate_models/step_streamline.onnx';b_path=root/'quant8/fork_rewrite.onnx'
 d['baseline_model_sha256']=sha(a_path);d['rewritten_model_sha256']=sha(b_path)
 a=ModelWrapper(str(a_path));b=ModelWrapper(str(b_path))
 x=np.load(p/'inputs.npz')['x'];meta=json.loads((p/'inputs.json').read_text());assert x.shape==(3,3,224,224)
 for i,name in enumerate(meta['names']):
  d['state']='running';d['case']=name;save()
  y=[]
  for m in (a,b):
   t=time.monotonic();z=execute_onnx(m,{m.graph.input[0].name:x[i:i+1]})[m.graph.output[0].name]
   y.append((np.asarray(z).copy(),time.monotonic()-t))
  u,v=y[0][0],y[1][0];assert u.shape==v.shape and np.isfinite(u).all() and np.isfinite(v).all()
  delta=np.abs(u-v)
  d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][i],'total_outputs':int(u.size),'exact_matches':int(np.count_nonzero(u==v)),'max_abs_error':float(delta.max()),'baseline_top1':int(u.argmax()),'rewritten_top1':int(v.argmax()),'baseline_seconds':y[0][1],'rewritten_seconds':y[1][1]})
  save()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
