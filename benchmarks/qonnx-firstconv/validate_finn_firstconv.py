import numpy as np,time
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.core.onnx_exec import execute_onnx
from finn.util.test import execute_parent
root='/home/user/ai-toolchain-benchmark-20261208/rf/'
p=root+'finn/first_ooc2/intermediate_models/'
child=ModelWrapper(p+'step_create_stitched_ip.onnx');child.set_metadata_prop('exec_mode','rtlsim');child.save(root+'finn/first_ooc2/child_rtlsim.onnx')
parent=p+'dataflow_parent.onnx';original=ModelWrapper(root+'finn/first_conv_qonnx.onnx').transform(InferShapes());x=np.load(root+'heldout220.npz')['x'];t=time.monotonic()
for i in range(3):
 a=x[i:i+1,:,None,:].astype(np.float32);gold=execute_onnx(original,{original.graph.input[0].name:a})[original.graph.output[0].name]
 actual=execute_parent(parent,root+'finn/first_ooc2/child_rtlsim.onnx',a)
 actual=np.asarray(actual).reshape(gold.shape);print('SAMPLE',i,'MAX_ABS',float(np.max(np.abs(actual-gold))),'EXACT',bool(np.array_equal(actual,gold)),flush=True)
print('ELAPSED',time.monotonic()-t)
