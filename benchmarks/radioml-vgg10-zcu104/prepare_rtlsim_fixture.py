import json,time
from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path(__file__).resolve().parent
m=ModelWrapper(str(root/'preprocessed.onnx'))
shape=m.get_tensor_shape(m.graph.input[0].name)
rng=np.random.default_rng(240)
x=rng.integers(-8,8,size=shape).astype(np.float32)
t=time.monotonic()
y=execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name]
np.save(root/'verify_input_synthetic.npy',x)
np.save(root/'verify_expected_synthetic.npy',y)
out={'input':'seed 240 uniform integer [-8,7]; synthetic not real RadioML RF sample','input_shape':list(x.shape),'output_shape':list(y.shape),'output':y.reshape(-1).tolist(),'source':'preprocessed QONNX model','elapsed_seconds':time.monotonic()-t}
(root/'verify_fixture.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out),flush=True)
