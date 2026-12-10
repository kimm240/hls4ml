from pathlib import Path
import json
import numpy as np,onnx,torch
import torch.nn.functional as F
from onnx import numpy_helper
root=Path(__file__).resolve().parents[2]
m=onnx.load(root/'model.onnx')
n=next(n for n in m.graph.node if n.op_type=='Conv')
init={i.name:numpy_helper.to_array(i) for i in m.graph.initializer}
x=np.fromfile('input_nchw.f32',np.float32)
actual={'x':np.fromfile('actual_quant_input.f32',np.float32),
        'w':np.fromfile('actual_quant_weights.f32',np.float32),
        'b':np.fromfile('actual_quant_bias.f32',np.float32)}
original={'x':x,'w':np.transpose(init[n.input[1]],(2,3,1,0)).reshape(-1),'b':init[n.input[2]]}
r={}
for k in actual:
 q=np.floor(original[k]*1024)/1024
 e=actual[k]-q
 r[k]={'count':int(q.size),'unequal':int(np.count_nonzero(e)),'max_abs':float(np.abs(e).max()),'mean_signed':float(e.mean()),'first_differences':np.flatnonzero(e)[:5].tolist()}
Path('fixed_input_weight_dump_comparison.json').write_text(json.dumps(r,indent=2)+'\n')
w=actual['w'].reshape(7,7,3,64).transpose(3,2,0,1).copy()
torch.set_num_threads(2)
with torch.no_grad():
 y=F.conv2d(torch.from_numpy(actual['x'].reshape(1,3,224,224)),torch.from_numpy(w),torch.from_numpy(actual['b']),stride=2,padding=3).numpy().transpose(0,2,3,1).reshape(-1)
a=np.fromfile('actual_nhwc.f32',np.float32)
err=abs(a-y)
r={'scope':'first convolution one image; PyTorch FP32 accumulation using dumped actual ap_fixed input/weights/bias vs HLS C++',
   'count':int(a.size),'max_abs_error':float(err.max()),'mean_abs_error':float(err.mean())}
Path('actual_fixed_values_reference.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
w0=original['w']
q=np.floor(w0*1024)/1024
sel=actual['w']!=q
r={'scope':'comparison of ONNX FP32 weights to generated decimal-loaded ap_fixed weights; first conv',
   'different_count':int(sel.sum()),'different_original_weight_max_abs':float(abs(w0[sel]).max()) if sel.any() else 0.0,
   'different_weights_all_negative':bool((w0[sel]<0).all()),'actual_values_all_zero':bool((actual['w'][sel]==0).all())}
Path('tiny_weight_differences.json').write_text(json.dumps(r,indent=2)+'\n')
