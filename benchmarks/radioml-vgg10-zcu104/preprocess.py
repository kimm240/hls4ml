import os,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.custom_op.registry import getCustomOp
from qonnx.transformation.change_3d_tensors_to_4d import Change3DTo4DTensors
os.chdir('/home/user/ai-toolchain-benchmark-20261208');a=ModelWrapper('finn-examples-research/build/vgg10-radioml/models/radioml_w4a4_small_tidy.onnx');a=a.transform(InferShapes());b=a.transform(Change3DTo4DTensors());b.save('radioml_vgg10/preprocessed.onnx');print('input',b.get_tensor_shape(b.graph.input[0].name),flush=True)
for node in a.graph.node:
 if node.op_type == "MultiThreshold" and len(a.get_tensor_shape(node.input[0])) == 3:getCustomOp(node).set_nodeattr("data_layout","NCW")
rng=np.random.default_rng(42)
for i in range(3):
 x=rng.integers(-8,8,size=(1,2,1024)).astype(np.float32);y=execute_onnx(a,{a.graph.input[0].name:x});shape=b.get_tensor_shape(b.graph.input[0].name);z=execute_onnx(b,{b.graph.input[0].name:x.reshape(shape)});print('sample',i,'original',list(y.values())[0].tolist(),'transformed',list(z.values())[0].tolist(),flush=True)
