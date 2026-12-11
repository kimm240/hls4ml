from pathlib import Path
from functools import partial
import datetime,hashlib,json,math,time,traceback
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from finn.analysis.fpgadataflow.res_estimation import res_estimation
from finn.analysis.fpgadataflow.op_and_param_counts import aggregate_dict_keys
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn');p=root/'w6a8_requant_external_estimate_20261212'
d={'state':'running','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'analysis-only W6/A8 Requant and external weight attribute scenario','limits':['not implemented external memory','17 Requant nodes have unmodeled resource placeholders','no DMA, interconnect or buffers','traffic assumes all weights replayed per input vector with no caching; not general lower bound','not hardware latency or physical fit']}
t=time.monotonic()
try:
 src=root/'mixedpc_requant_option_20261212/w6/estimate/phase_optimize_hardware.onnx'
 d['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest();m=ModelWrapper(str(src))
 d['requant_nodes']=sum(n.op_type.startswith('Requant') for n in m.graph.node)
 d['baseline']=aggregate_dict_keys(m.analysis(partial(res_estimation,fpgapart='xczu7ev-ffvc1156-2-e')))
 rows=[]
 for n in m.graph.node:
  if not n.op_type.startswith('MVAU'):continue
  x=getCustomOp(n);mw=int(x.get_nodeattr('MW'));mh=int(x.get_nodeattr('MH'));bits=int(x.get_input_datatype(1).bitwidth());vectors=math.prod(int(z) for z in x.get_nodeattr('numInputVectors'))
  rows.append({'name':n.name,'type':n.op_type,'original_mem_mode':x.get_nodeattr('mem_mode'),'MW':mw,'MH':mh,'bits':bits,'vectors':vectors,'stream_bits_no_cache':mw*mh*bits*vectors})
  x.set_nodeattr('mem_mode','external')
 d['hypothetical_external']=aggregate_dict_keys(m.analysis(partial(res_estimation,fpgapart='xczu7ev-ffvc1156-2-e')))
 d.update(nodes=rows,changed_mvau_count=len(rows),no_cache_weight_bytes_assumption=math.ceil(sum(z['stream_bits_no_cache'] for z in rows)/8),state='completed')
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(p/'result.json').write_text(json.dumps(d,indent=2)+'\n')
print(d['state'],d.get('changed_mvau_count'),d.get('no_cache_weight_bytes_assumption'))
