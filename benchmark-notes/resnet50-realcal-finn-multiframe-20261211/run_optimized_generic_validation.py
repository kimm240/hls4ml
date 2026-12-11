from pathlib import Path
import json,os,time,traceback,hashlib,datetime
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.custom_op.registry import getCustomOp
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_optimized_generic_validation_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Compare candidate graph with optimized FINN partition mapped from HLS/RTL subclasses to generic Python behavioral operators','limits':['generic Python behavior ignores generated RTL implementation and may not model finite-width overflow','mapping specialized op classes back to generic is diagnostic only, not an official FINN simulator','three images cannot prove general equivalence','compares with rewritten candidate, not FP32 or labels','input Transpose reproduced on CPU'],'cases':[],'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
try:
 source=root/'realcal_global_pool_reorder_20261211/candidate.onnx';target=root/'realcal_global_pool_estimate_20261211/phase_optimize_hardware.onnx'
 d['source_sha256']=hashlib.sha256(source.read_bytes()).hexdigest();d['optimized_sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
 a=ModelWrapper(str(source));b=ModelWrapper(str(target));changed=[]
 for node in b.graph.node:
  if node.domain not in ('finn.custom_op.fpgadataflow.hls','finn.custom_op.fpgadataflow.rtl'):raise ValueError('unexpected domain '+node.domain)
  old=node.op_type
  if not (old.endswith('_hls') or old.endswith('_rtl')):raise ValueError('unexpected specialized op '+old)
  node.op_type=old[:-4];node.domain='finn.custom_op.fpgadataflow'
  getCustomOp(node)
  changed.append({'name':node.name,'from':old,'to':node.op_type})
 d['remapped_nodes']=len(changed);d['mapping']=changed
 b.save(str(p/'genericized.onnx'))
 inp=root/'fork_rewrite_multiframe_20261211';meta=json.loads((inp/'inputs.json').read_text());x=np.load(inp/'inputs.npz')['x']
 for i,name in enumerate(meta['names']):
  d.update(current_case=name,state='running');save();ys=[];times=[]
  for m,xx in [(a,x[i:i+1]),(b,x[i:i+1].transpose(0,2,3,1))]:
   t=time.monotonic();y=np.asarray(execute_onnx(m,{m.graph.input[0].name:xx})[m.graph.output[0].name]).copy();times.append(time.monotonic()-t);ys.append(y)
  u,v=ys;assert u.shape==v.shape and np.isfinite(u).all() and np.isfinite(v).all()
  diff=np.abs(u-v);d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][i],'exact_matches':int(np.count_nonzero(diff==0)),'total_scores':int(u.size),'max_abs_difference':float(diff.max()),'mean_abs_difference':float(diff.mean()),'top1_candidate':int(u.argmax()),'top1_optimized_generic':int(v.argmax()),'seconds':times});save()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
