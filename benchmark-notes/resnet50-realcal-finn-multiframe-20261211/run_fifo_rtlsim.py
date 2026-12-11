from pathlib import Path
import os,time,json,traceback,datetime
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.custom_op.registry import getCustomOp
from finn.custom_op.fpgadataflow.rtlbackend import RTLBackend
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn');p=root/'realcal_fifo_rtlsim_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'XSim RTL behavior of a real ResNet50 depth-2 4096-bit FIFO using actual bus-image intermediate tensor','node':'StreamingFIFO_rtl_231','limits':['single FIFO, not stitched pipeline or model','one real input cannot prove general correctness; no explicit downstream backpressure stress','node-level XSim no CPU, transfer or post-route delay','4 GiB per-process virtual memory limit']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t0=time.monotonic();save()
try:
 m=ModelWrapper(str(root/'realcal_link_rtl_codegen_20261211/result_model.onnx'))
 generic=ModelWrapper(str(root/'realcal_fifo_insertion_20261211/genericized.onnx'))
 n=next(n for n in m.graph.node if n.name==d['node']);g=next(n for n in generic.graph.node if n.name==d['node'])
 assert list(n.input)==list(g.input) and list(n.output)==list(g.output)
 i=getCustomOp(n);d.update(input_shape=list(i.get_normal_input_shape()),input_width=i.get_instream_width(),output_width=i.get_outstream_width(),datatype=str(i.get_input_datatype()))
 d['state']='preparing_rtlsim';save();t=time.monotonic();i.prepare_rtlsim();d['prepare_seconds']=time.monotonic()-t;i.set_nodeattr('exec_mode','rtlsim')
 inp=root/'fork_rewrite_multiframe_20261211';meta=json.loads((inp/'inputs.json').read_text());x=np.load(inp/'inputs.npz')['x'][0:1]
 d['state']='capturing_input';save();t=time.monotonic();ctx=execute_onnx(generic,{generic.graph.input[0].name:x.transpose(0,2,3,1)},return_full_exec_context=True);d['capture_seconds']=time.monotonic()-t
 want=np.asarray(ctx[n.output[0]]).copy();data=np.asarray(ctx[n.input[0]]);assert np.isfinite(data).all()
 d.update(state='simulating',input_sha256=meta['input_sha256'][0],elements=int(data.size),input_min=float(data.min()),input_max=float(data.max()));save()
 t=time.monotonic();RTLBackend.execute_node(i,ctx,m.graph);d['simulation_seconds']=time.monotonic()-t
 got=np.asarray(ctx[n.output[0]]);assert got.shape==want.shape
 assert i.get_nodeattr('cycles_rtlsim') > 0, 'No RTL cycles recorded'
 diff=np.abs(got-want);d.update(exact_matches=int(np.count_nonzero(diff==0)),max_abs_error=float(diff.max()),cycles_rtlsim=i.get_nodeattr('cycles_rtlsim'),state='completed')
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
