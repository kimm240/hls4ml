from pathlib import Path
import json,os,time,traceback,hashlib,datetime
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_converted_python_validation_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Compare QONNX candidate vs generic FINN hardware-operation graph in Python on same 3 inputs','limits':['Python behavior of generic hardware ops only, not generated RTL, cycle accuracy, or board inference','three inputs cannot prove equivalence','compares to rewritten QONNX, not original FP32','not an accuracy benchmark'],'cases':[],'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
try:
 source=root/'realcal_global_pool_reorder_20261211/candidate.onnx';target=root/'realcal_global_pool_reorder_20261211/converted.onnx'
 d['source_sha256']=hashlib.sha256(source.read_bytes()).hexdigest();d['converted_sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
 a=ModelWrapper(str(source));b=ModelWrapper(str(target))
 inp=root/'fork_rewrite_multiframe_20261211';meta=json.loads((inp/'inputs.json').read_text());x=np.load(inp/'inputs.npz')['x']
 for i,name in enumerate(meta['names']):
  d.update(current_case=name,state='running');save();ys=[];times=[]
  for m in [a,b]:
   t=time.monotonic();y=np.asarray(execute_onnx(m,{m.graph.input[0].name:x[i:i+1]})[m.graph.output[0].name]).copy();times.append(time.monotonic()-t);ys.append(y)
  u,v=ys;assert u.shape==v.shape and np.isfinite(u).all() and np.isfinite(v).all()
  diff=np.abs(u-v);d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][i],'exact_matches':int(np.count_nonzero(diff==0)),'total_scores':int(u.size),'max_abs_difference':float(diff.max()),'mean_abs_difference':float(diff.mean()),'top1_candidate':int(u.argmax()),'top1_converted':int(v.argmax()),'seconds':times});save()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
