from pathlib import Path
import json,os,time,traceback,datetime
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from finn.transformation.fpgadataflow.hlssynth_ip import HLSSynthIP
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_finn_floatmul_hls_synth_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Synthesize one generated final-layer elementwise multiplication IP from calibrated ResNet50 FINN partition','node':'ElementwiseMul_hls_35','target':'xczu7ev-ffvc1156-2-e','clock_ns':10,'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':['one actual model operator, not whole ResNet50 synthesis','not a routed design or FPGA measurement','not functional or RTL simulation','shared host and per-process 6 GiB virtual-memory cap']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
save();t=time.monotonic()
try:
 m=ModelWrapper(str(root/'realcal_full_codegen_legal_simd_20261211/result_model.onnx'))
 n=next(v for v in m.graph.node if v.name==d['node']);inst=getCustomOp(n)
 d['node_type']=n.op_type;d['code_directory']=inst.get_nodeattr('code_gen_dir_ipgen');d['lhs_dtype']=inst.get_nodeattr('lhs_dtype');d['rhs_dtype']=inst.get_nodeattr('rhs_dtype');d['output_dtype']=inst.get_nodeattr('out_dtype')
 d['state']='synthesizing';save();HLSSynthIP(d['target'],num_workers=1).applyNodeLocal(n)
 d['ipgen_path']=inst.get_nodeattr('ipgen_path');d['ip_path']=inst.get_nodeattr('ip_path');m.save(str(p/'with_synthesized_node.onnx'));d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
