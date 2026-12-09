"""Extract exact QONNX quantized first-conv tensors for direct-HLS/RTL work."""
import json,time,traceback
from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_shapes import InferShapes
root=Path(__file__).resolve().parent.parent
out=root/'direct_firstconv'
start=time.monotonic()
d={'status':'started','scope':'first convolution only, not complete model','source':'EuroSAT ResNet18 Brevitas per-channel QONNX, held-out input 0'}
try:
 m=ModelWrapper(str(root/'finn_perchannel/model_qonnx.onnx')).transform(InferShapes())
 x=np.load(root/'test_subset.npz')['x'][:1]
 ctx=execute_onnx(m,{m.graph.input[0].name:x},return_full_exec_context=True)
 first=next(n for n in m.graph.node if n.op_type=='Conv')
 qx=np.asarray(ctx[first.input[0]],dtype=np.float32)
 qw=np.asarray(ctx[first.input[1]],dtype=np.float32)
 print('quantized shapes',qx.shape,qw.shape,flush=True)
 import torch
 import torch.nn.functional as F
 torch.set_num_threads(2)
 with torch.no_grad():
  ref=F.conv2d(torch.from_numpy(qx),torch.from_numpy(qw),stride=2,padding=3).numpy()
 direct=np.asarray(ctx[first.output[0]])
 d.update(status='extracted',input_shape=list(qx.shape),weight_shape=list(qw.shape),output_shape=list(ref.shape),float_conv_max_abs_error=float(np.max(np.abs(ref-direct))),stride=2,padding=3)
 np.savez_compressed(out/'firstconv_float_fixture.npz',input=qx,weight=qw,output=ref,row_id=np.load(root/'test_subset.npz')['row_ids'][0])
except Exception as e:d.update(status='failed',error=str(e),traceback=traceback.format_exc());print(d['traceback'],flush=True)
d['elapsed_seconds']=time.monotonic()-start
(out/'fixture_result.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2),flush=True)
