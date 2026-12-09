import json
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from qonnx.core.modelwrapper import ModelWrapper
root=Path(__file__).resolve().parent.parent
out=root/'direct_firstconv'
m=ModelWrapper(str(root/'finn_perchannel/model_qonnx.onnx'))
qs=[n for n in m.graph.node if n.op_type=='Quant'][:2]
sx=float(m.get_initializer(qs[0].input[1]))
sw=m.get_initializer(qs[1].input[1]).astype(np.float32)
d=np.load(out/'firstconv_float_fixture.npz')
qx=np.rint(d['input']/sx)
qw=np.rint(d['weight']/sw)
assert np.max(np.abs(qx))<=128 and np.max(np.abs(qw))<=128
assert np.allclose(qx*sx,d['input'],rtol=1e-5,atol=1e-7)
assert np.allclose(qw*sw,d['weight'],rtol=1e-5,atol=1e-7)
torch.set_num_threads(2)
with torch.no_grad():
 conv=F.conv2d(torch.from_numpy(qx.astype(np.float32)),torch.from_numpy(qw.astype(np.float32)),stride=2,padding=3).numpy()
integer=np.rint(conv).astype(np.int32)
assert np.array_equal(conv,integer.astype(np.float32))
expected=integer.astype(np.float32)*sx*sw.reshape(1,64,1,1)
err=float(np.max(np.abs(expected-d['output'])))
np.savez_compressed(out/'firstconv_int_fixture.npz',input=qx.astype(np.int8),weight=qw.astype(np.int8),output=integer,input_scale=np.array(sx),weight_scale=sw,row_id=d['row_id'])
info={'status':'prepared','input_scale':sx,'weight_scale_shape':list(sw.shape),'scaled_vs_float_max_abs_error':err,'numeric':'signed int8 inputs and weights; int32 exact accumulation; per-output-channel dequantization outside IP','rows':1,'model_scope':'first convolution only'}
(out/'integer_fixture_result.json').write_text(json.dumps(info,indent=2)+'\n')
print(json.dumps(info,indent=2))
