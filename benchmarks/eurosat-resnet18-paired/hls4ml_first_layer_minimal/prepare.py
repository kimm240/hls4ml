from pathlib import Path
import json
import numpy as np
import onnx
from onnx import numpy_helper
import torch
import torch.nn.functional as F
root=Path(__file__).resolve().parents[2]
d=Path(__file__).resolve().parent
data=np.load(root/'test_subset.npz')
x=np.asarray(data['x'][0:1],dtype=np.float32)
m=onnx.load(root/'model.onnx')
n=next(n for n in m.graph.node if n.op_type=='Conv')
init={i.name:numpy_helper.to_array(i) for i in m.graph.initializer}
w=np.asarray(init[n.input[1]],dtype=np.float32)
b=np.asarray(init[n.input[2]],dtype=np.float32)
assert x.shape==(1,3,224,224) and w.shape==(64,3,7,7) and b.shape==(64,)
torch.set_num_threads(2)
with torch.no_grad():
 y=F.conv2d(torch.from_numpy(x),torch.from_numpy(w),torch.from_numpy(b),stride=2,padding=3).numpy()
x.tofile(d/'input_nchw.f32')
np.transpose(y,(0,2,3,1)).copy().tofile(d/'expected_nhwc.f32')
(d/'fixture.json').write_text(json.dumps({'model':'model.onnx','row_id':str(data['row_ids'][0]),'input_shape':list(x.shape),'output_shape':list(y.shape),'scope':'first conv float CPU vs generated HLS fixed-point first conv'},indent=2)+'\n')
print('prepared',x.shape,y.shape,flush=True)
