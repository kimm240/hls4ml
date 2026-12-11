from pathlib import Path
import json,time,traceback,os,datetime,hashlib,math
from functools import partial
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from finn.analysis.fpgadataflow.res_estimation import res_estimation
from finn.analysis.fpgadataflow.op_and_param_counts import aggregate_dict_keys
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'quant4_external_stream_estimate_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'Hypothetical analytical W4A4 external MVAU weight streaming','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':['analysis-only graph attribute change; no generated external-stream model or controller','weight traffic assumes full matrix streamed once per input vector; lower bound without port padding, protocol and DDR inefficiency','no FIFOs, stream converters, weight DMA, memory arbitration, timing or integration included','FINN resource estimates have known omissions and are not synthesis or physical fit','W4A4 fake quant agreed with FP32 top1 on 0/32 unlabeled images','default folding, no optimization; one cannot infer measured FPGA speed']}
t=time.monotonic()
try:
 path=root/'quant4_gap_partition_estimate_20261211/phase_optimize_hardware.onnx'
 m=ModelWrapper(str(path));d['source_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 baseline=m.analysis(partial(res_estimation,fpgapart='xczu7ev-ffvc1156-2-e'))
 d['baseline']=aggregate_dict_keys(baseline);rows=[]
 for node in m.graph.node:
  if not node.op_type.startswith('MVAU'):continue
  inst=getCustomOp(node);old=inst.get_nodeattr('mem_mode')
  mw=int(inst.get_nodeattr('MW'));mh=int(inst.get_nodeattr('MH'));bits=int(inst.get_input_datatype(1).bitwidth());vectors=math.prod(int(x) for x in inst.get_nodeattr('numInputVectors'))
  rows.append({'name':node.name,'type':node.op_type,'prior_mem_mode':old,'MW':mw,'MH':mh,'weight_bits':bits,'input_vectors':vectors,'ideal_weight_bits_per_inference':mw*mh*bits*vectors})
  inst.set_nodeattr('mem_mode','external')
 after=m.analysis(partial(res_estimation,fpgapart='xczu7ev-ffvc1156-2-e'));d['external_estimate']=aggregate_dict_keys(after)
 d['nodes']=rows;d['changed_nodes']=len(rows);d['ideal_stream_bits_per_inference']=sum(r['ideal_weight_bits_per_inference'] for r in rows);d['ideal_stream_bytes_per_inference']=math.ceil(d['ideal_stream_bits_per_inference']/8)
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(p/'result.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps({k:v for k,v in d.items() if k!='nodes'},indent=2))
