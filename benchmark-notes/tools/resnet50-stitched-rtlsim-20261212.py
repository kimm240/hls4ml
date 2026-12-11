from pathlib import Path
import os,json,datetime,time,hashlib,traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx as qexecute
from finn.core.onnx_exec import execute_onnx as fexecute
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_full_stitched_rtlsim_20261212';p.mkdir(exist_ok=True)
d={'state':'starting','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'one real input: entire older one-image-calibrated FINN stitched partition XSim vs QONNX candidate','limits':['only one input; not dataset accuracy','CPU input transpose outside FPGA partition','default FIFO depth 2 unverified; possible deadlock','not board execution, P&R, fit or timing closure','liveness watchdog 5 billion cycles; may require substantial runtime','existing copied wrapper may refer to original weight paths']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
t=time.monotonic();save()
try:
 stitch=root/'realcal_full_stitch_attempt_20261212'
 prior=json.loads((stitch/'result.json').read_text())
 if prior['state']!='completed':raise RuntimeError('stitch not completed: '+str(prior.get('state')))
 target=stitch/'stitched_model.onnx';ref=root/'realcal_global_pool_reorder_20261211/candidate.onnx';inputs=root/'fork_rewrite_multiframe_20261211/inputs.npz'
 d['stitched_sha256']=sha(target);d['reference_sha256']=sha(ref);d['input_archive_sha256']=sha(inputs)
 m=ModelWrapper(str(target));a=ModelWrapper(str(ref))
 x=np.load(inputs)['x'][0:1].copy();xx=x.transpose(0,2,3,1).copy();d['input_tensor_sha256']=hashlib.sha256(x.tobytes()).hexdigest()
 assert tuple(xx.shape)==tuple(m.get_tensor_shape(m.graph.input[0].name))
 d['state']='reference_cpu';save();s=time.monotonic()
 expected=np.asarray(qexecute(a,{a.graph.input[0].name:x})[a.graph.output[0].name]).copy();d['reference_seconds']=time.monotonic()-s
 assert np.isfinite(expected).all();np.save(p/'expected.npy',expected)
 m.set_metadata_prop('exec_mode','rtlsim')
 d['state']='rtl_compile_and_simulation';save();s=time.monotonic()
 actual=np.asarray(fexecute(m,{m.graph.input[0].name:xx})[m.graph.output[0].name]).copy()
 d['rtl_compile_and_simulation_seconds']=time.monotonic()-s
 np.save(p/'actual.npy',actual)
 assert actual.shape==expected.shape and np.isfinite(actual).all()
 diff=np.abs(actual-expected);d['scores']=int(actual.size);d['exact_matches']=int(np.sum(diff==0));d['max_abs_error']=float(diff.max());d['expected_top1']=int(expected.argmax());d['actual_top1']=int(actual.argmax());d['cycles_rtlsim']=m.get_metadata_prop('cycles_rtlsim')
 d['state']='passed' if np.array_equal(actual,expected) else 'mismatch'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
