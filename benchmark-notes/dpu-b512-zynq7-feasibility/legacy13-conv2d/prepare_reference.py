import onnx, onnxruntime as ort, numpy as np
from onnx import numpy_helper
p='/home/user/ai-toolchain-benchmark-20261208/rf/'
m=onnx.load(p+'small_rf_resnet.onnx')
np.savez(p+'legacy13_rf_original_weights.npz',**{t.name:numpy_helper.to_array(t) for t in m.graph.initializer})
d=np.load(p+'heldout220.npz')
print('heldout keys',list(d.keys()))
s=ort.InferenceSession(p+'small_rf_resnet.onnx',providers=['CPUExecutionProvider'])
x=d['x'].astype(np.float32)
y=np.concatenate([s.run(None, {'iq':row[None]})[0] for row in x],axis=0)
np.savez(p+'legacy13_rf_fp32_reference.npz', x=x, y=y)
print('REFERENCE',x.shape,y.shape)
