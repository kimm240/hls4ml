
from pathlib import Path
import datetime,hashlib,json,os,time,traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.custom_op.registry import getCustomOp
from finn.transformation.fpgadataflow.prepare_ip import _codegen_single_node
from finn.transformation.fpgadataflow.hlssynth_ip import HLSSynthIP
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
f=root/'finn';p=f/'w6_requant_external_mvau_rtlsim_20261212'
d={'state':'starting','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'one intermediate position of an actual W6 ResNet50 MVAU with direct external weight stream','target':'xczu7ev-ffvc1156-2-e','clock_ns':10,'limits':['one node and one position from one model input','external weights are directly streamed in simulation, no DDR AXI DMA arbitration or host transfers','generic behavioral graph is diagnostic, may not model finite-width effects','not full model correctness, FPGA capacity, actual clock or end-to-end latency','shared host with 6 GiB process virtual memory cap']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t=time.monotonic();save()
try:
 source=f/'mixedpc_requant_option_20261212/w6/estimate/phase_optimize_hardware.onnx'
 d['source_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
 hardware=ModelWrapper(str(source));generic=ModelWrapper(str(source))
 for n in generic.graph.node:
  assert n.domain in ('finn.custom_op.fpgadataflow.hls','finn.custom_op.fpgadataflow.rtl')
  assert n.op_type.endswith(('_hls','_rtl'))
  n.op_type=n.op_type[:-4];n.domain='finn.custom_op.fpgadataflow';getCustomOp(n)
 node=next(n for n in hardware.graph.node if n.name=='MVAU_hls_1')
 refnode=next(n for n in generic.graph.node if n.name==node.name)
 assert list(node.input)==list(refnode.input) and list(node.output)==list(refnode.output)
 inst=getCustomOp(node);d['original_mem_mode']=inst.get_nodeattr('mem_mode')
 d['node_attributes']={k:inst.get_nodeattr(k) for k in ['MW','MH','SIMD','PE','inputDataType','weightDataType','outputDataType']}
 x=np.load(root/'vitis_ai_realcal32_20261211/inputs.npz')['x'][0:1]
 d['input_sha256']=hashlib.sha256(x.tobytes()).hexdigest()
 d['state']='reference';save();ts=time.monotonic()
 ctx=execute_onnx(generic,{generic.graph.input[0].name:x.transpose(0,2,3,1)},return_full_exec_context=True)
 d['generic_reference_seconds']=time.monotonic()-ts
 vals=np.asarray(ctx[node.input[0]]);want=np.asarray(ctx[node.output[0]])
 assert vals.ndim==4 and want.ndim==4 and vals.shape[:3]==want.shape[:3]
 pixel=vals[0:1,0:1,0:1,:].copy();expected=want[0:1,0:1,0:1,:].copy()
 d['input_shape']=list(pixel.shape);d['expected_shape']=list(expected.shape);d['pixel_sha256']=hashlib.sha256(pixel.tobytes()).hexdigest()
 inst.set_nodeattr('mem_mode','external');inst.set_nodeattr('code_gen_dir_ipgen','')
 d['state']='codegen';save();ts=time.monotonic();_codegen_single_node(node,hardware,d['target'],d['clock_ns']);d['codegen_seconds']=time.monotonic()-ts
 d['state']='hls_synthesis';save();ts=time.monotonic();HLSSynthIP(d['target'],num_workers=1).applyNodeLocal(node);d['hls_synthesis_seconds']=time.monotonic()-ts
 d['ip_path']=inst.get_nodeattr('ip_path');assert Path(d['ip_path']).is_dir()
 inst.set_nodeattr('numInputVectors',[1,1,1]);d['analytical_cycles_single_pixel']=int(inst.get_exp_cycles());ctx[node.input[0]]=pixel
 d['state']='prepare_rtlsim';save();ts=time.monotonic();inst.prepare_rtlsim();d['prepare_rtlsim_seconds']=time.monotonic()-ts
 scratch=p/'io';scratch.mkdir(exist_ok=True);inst.set_nodeattr('code_gen_dir_ipgen',str(scratch));inst.set_nodeattr('exec_mode','rtlsim')
 d['state']='execute_rtlsim';save();ts=time.monotonic();inst.execute_node(ctx,hardware.graph);d['rtl_wall_seconds']=time.monotonic()-ts
 got=np.asarray(ctx[node.output[0]]);assert got.shape==expected.shape and np.isfinite(got).all()
 delta=np.abs(got-expected);d.update(state='completed',elements=int(got.size),exact_matches=int(np.count_nonzero(delta==0)),max_abs_error=float(delta.max()),cycles_rtlsim=int(inst.get_nodeattr('cycles_rtlsim')))
 np.savez_compressed(p/'vectors.npz',input=pixel,expected=expected,actual=got)
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
