from pathlib import Path
import os,time,json,traceback,hashlib,datetime
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.custom_op.registry import getCustomOp
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_floatmul_rtlsim_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Single real ResNet50 final float multiply node FINN XSim RTL simulation vs generic Python, three actual model intermediate tensors','node':'ElementwiseMul_hls_35','limits':['single operator only; not full model, board or post-route simulation','three inputs are not general correctness proof','timing includes only this layer and tool overhead','4 GiB per-process virtual memory cap may prevent simulation']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
save();t0=time.monotonic()
try:
 s=root/'realcal_finn_floatmul_hls_synth_20261211/with_synthesized_node.onnx'
 g=root/'realcal_optimized_generic_validation_20261211/genericized.onnx'
 m=ModelWrapper(str(s));generic=ModelWrapper(str(g))
 node=next(n for n in m.graph.node if n.name==d['node']);inst=getCustomOp(node)
 refnode=next(n for n in generic.graph.node if n.name==d['node'])
 assert list(node.input)==list(refnode.input) and list(node.output)==list(refnode.output)
 d['ip_path']=inst.get_nodeattr('ip_path');d['input_names']=list(node.input);d['output_name']=node.output[0]
 d['state']='preparing_rtlsim';save();t=time.monotonic();inst.prepare_rtlsim();d['prepare_seconds']=time.monotonic()-t
 d['rtlsim_so']=inst.get_nodeattr('rtlsim_so');inst.set_nodeattr('exec_mode','rtlsim')
 inp=root/'fork_rewrite_multiframe_20261211';meta=json.loads((inp/'inputs.json').read_text());x=np.load(inp/'inputs.npz')['x'];d['cases']=[]
 for i,name in enumerate(meta['names']):
  d.update(state='executing',current_case=name);save()
  t=time.monotonic();ctx=execute_onnx(generic,{generic.graph.input[0].name:x[i:i+1].transpose(0,2,3,1)},return_full_exec_context=True);dsec=time.monotonic()-t
  want=np.asarray(ctx[node.output[0]]).copy();vals=np.asarray(ctx[node.input[0]])
  dmin=float(vals.min());dmax=float(vals.max());assert np.all(vals==np.rint(vals)) and dmin>=-(2**26) and dmax<2**26
  t=time.monotonic();inst.execute_node(ctx,m.graph);ssec=time.monotonic()-t;got=np.asarray(ctx[node.output[0]])
  assert want.shape==got.shape and np.isfinite(want).all() and np.isfinite(got).all()
  diff=np.abs(want-got)
  d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][i],'elements':int(want.size),'exact_matches':int(np.count_nonzero(diff==0)),'max_abs_error':float(diff.max()),'mean_abs_error':float(diff.mean()),'allclose_1e_5':bool(np.allclose(want,got,rtol=1e-5,atol=1e-5)),'rtl_seconds':ssec,'generic_graph_seconds':dsec,'input_min':dmin,'input_max':dmax,'cycles_rtlsim':inst.get_nodeattr('cycles_rtlsim')});save()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
