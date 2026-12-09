import os,numpy as np,json
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
os.chdir('/home/user/ai-toolchain-benchmark-20261208')
a=ModelWrapper('rf/finn/rf_integer8_full.onnx');b=ModelWrapper('rf/finn/output_integer8/intermediate_models/step_streamline.onnx');d=np.load('rf/heldout220.npz');s=json.load(open('rf/finn/rf_integer8_accuracy.json'))['input_scale']
for i,x in enumerate(d['x']):
 q=np.clip(np.rint(x[:,None,:]/s),-128,127).astype(np.float32)[None,:,:,:]
 def run(m):return execute_onnx(m,{m.graph.input[0].name:q})[m.graph.output[0].name]
 r=run(a);z=run(b);print(i,'maxerr',float(abs(r-z).max()),'argmax',int(r.argmax()),int(z.argmax()))
