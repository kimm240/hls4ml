import os,sys,json,time,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx as refexec
from finn.core.onnx_exec import execute_onnx as finexec
os.chdir('/home/user/ai-toolchain-benchmark-20261208')
p=sys.argv[1];m=ModelWrapper(p+'/intermediate_models/step_create_stitched_ip.onnx');m.set_metadata_prop('exec_mode','rtlsim');print('input',m.graph.input[0].name,m.get_tensor_shape(m.graph.input[0].name),'output',m.graph.output[0].name,flush=True)
ref=ModelWrapper('rf/finn/rf_integer8_full.onnx');d=np.load('rf/heldout220.npz');s=json.load(open('rf/finn/rf_integer8_accuracy.json'))['input_scale']
for i,x in enumerate(d['x'][:3]):
 q=np.clip(np.rint(x[:,None,:]/s),-128,127).astype(np.float32)[None,:,:,:]; expected=refexec(ref,{'input':q})['output'];start=time.monotonic();out=finexec(m,{m.graph.input[0].name:q.transpose(0,2,3,1)})[m.graph.output[0].name];print('sample',i,'max_error',float(abs(expected-out).max()),'expected',expected.tolist(),'actual',out.tolist(),'sec',time.monotonic()-start,flush=True)
