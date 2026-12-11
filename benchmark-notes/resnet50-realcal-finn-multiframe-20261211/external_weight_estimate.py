from pathlib import Path
import json,time,traceback,os,collections
from functools import partial
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from finn.analysis.fpgadataflow.res_estimation import res_estimation
from finn.analysis.fpgadataflow.op_and_param_counts import aggregate_dict_keys
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_global_pool_estimate_20261211')
p=root/'external_weight_estimate.json'
d={'state':'running','scope':'Hypothetical analysis-only setting all MVAU weight memories to external stream','limitations':['No actual external memory controller, streams, topology, bandwidth or timing modeled','No code generation, partitioning, simulation, synthesis, or functional validation','Threshold memories remain on chip','Cannot claim the design will fit or run']}
def save():
 q=p.with_suffix('.tmp');q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p)
save()
try:
 m=ModelWrapper(str(root/'phase_optimize_hardware.onnx'));d['changed_nodes']=[]
 for node in m.graph.node:
  if not node.op_type.startswith('MVAU'):continue
  inst=getCustomOp(node);old=inst.get_nodeattr('mem_mode');inst.set_nodeattr('mem_mode','external')
  d['changed_nodes'].append({'name':node.name,'op_type':node.op_type,'previous_mode':old,'new_mode':'external'})
 t=time.monotonic();report=m.analysis(partial(res_estimation,fpgapart='xczu7ev-ffvc1156-2-e'));d['elapsed_seconds']=time.monotonic()-t
 d['estimated_total']=aggregate_dict_keys(report);d['node_count']=len(d['changed_nodes']);d['top_bram']=sorted([{'name':k,'bram18':v.get('BRAM_18K',0)} for k,v in report.items()],key=lambda x:x['bram18'],reverse=True)[:10]
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
