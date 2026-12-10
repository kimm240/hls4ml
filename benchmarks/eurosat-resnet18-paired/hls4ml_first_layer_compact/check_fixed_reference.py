import json
from pathlib import Path
import numpy as np, onnx, torch
import torch.nn.functional as F
from onnx import numpy_helper
root=Path(__file__).resolve().parents[2]
model=onnx.load(root/'model.onnx')
conv=next(n for n in model.graph.node if n.op_type=='Conv')
init={i.name:numpy_helper.to_array(i) for i in model.graph.initializer}
w=np.asarray(init[conv.input[1]],np.float32).copy()
b=np.asarray(init[conv.input[2]],np.float32).copy()
x=np.fromfile('input_nchw.f32',np.float32).reshape(1,3,224,224)
def trunc(t):
 return np.floor(t*1024)/1024
q=lambda t: np.ascontiguousarray(trunc(t),dtype=np.float32)
torch.set_num_threads(2)
with torch.no_grad():
 y=F.conv2d(torch.from_numpy(q(x)),torch.from_numpy(q(w)),torch.from_numpy(q(b)),stride=2,padding=3).numpy().transpose(0,2,3,1).reshape(-1)
a=np.fromfile('actual_nhwc.f32',np.float32)
err=np.abs(a-y)
r={'scope':'CPU emulation of fixed<16,6> input/weight/bias quantization vs compact-buffer HLS C++ first convolution; one image',
 'max_abs_error':float(err.max()),'mean_abs_error':float(err.mean()),'count':int(a.size),
 'rounding':'floor to 1/1024; no overflow expected for fixture','not_bit_exact':'PyTorch FP32 accumulation differs from ap_fixed accumulation'}
Path('fixed_reference_comparison.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
