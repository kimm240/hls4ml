from pathlib import Path
import os,time,json,traceback,datetime,hashlib
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from qonnx.transformation.general import GiveUniqueNodeNames
from finn.transformation.fpgadataflow.resolve_mem_high_performance import ResolveMemHighPerformance
from finn.transformation.fpgadataflow.prepare_ip import _codegen_single_node
from finn.util.fpgadataflow import is_hls_node,is_rtl_node
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_full_codegen_legal_simd_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'FINN per-node IP-generation preparation on optimized 200-node ResNet50 partition','target':'xczu7ev-ffvc1156-2-e','clock_ns':10,'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'nodes':[],'limits':['Generates HLS C++ and RTL templates per operator only; no HLS synthesis, stitched top-level, simulation or board bitstream','manual SIMD adjustments affect folding and old resource/latency estimates do not apply; stream widths not yet verified','original default folding exceeds target BRAM estimates','on shared machine with memory limit','CPU preprocessing transpose not included']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t0=time.monotonic();save()
try:
 path=root/'realcal_global_pool_estimate_20261211/phase_optimize_hardware.onnx'
 d['input_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();m=ModelWrapper(str(path))
 m=m.transform(GiveUniqueNodeNames()).transform(ResolveMemHighPerformance(10,None),apply_to_subgraphs=True)
 d['simd_adjustments']=[]
 for v in m.graph.node:
  if v.op_type!='MVAU_hls':continue
  inst=getCustomOp(v);mw=inst.get_nodeattr('MW');old=inst.get_nodeattr('SIMD')
  if old*1024>=mw:continue
  simd=next(x for x in range(old,mw+1) if mw%x==0 and x*1024>=mw)
  inst.set_nodeattr('SIMD',simd);d['simd_adjustments'].append({'name':v.name,'mw':mw,'before':old,'after':simd})
 d['total_nodes']=len(m.graph.node);save()
 for i,n in enumerate(m.graph.node):
  kind='HLS' if is_hls_node(n) else 'RTL' if is_rtl_node(n) else 'other'
  d.update(state='running',current_index=i,current_name=n.name,current_type=n.op_type);save();t=time.monotonic()
  try:
   if kind!='other':_codegen_single_node(n,m,d['target'],d['clock_ns'])
   d['nodes'].append({'index':i,'name':n.name,'op_type':n.op_type,'kind':kind,'status':'completed' if kind!='other' else 'skipped','seconds':time.monotonic()-t})
  except Exception as e:
   d['nodes'].append({'index':i,'name':n.name,'op_type':n.op_type,'kind':kind,'status':'failed','seconds':time.monotonic()-t,'error':repr(e),'traceback':traceback.format_exc()});d['state']='failed';break
  if (i+1)%10==0:m.save(str(p/'partial.onnx'));save()
 else:d['state']='completed'
 m.save(str(p/'result_model.onnx'))
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
