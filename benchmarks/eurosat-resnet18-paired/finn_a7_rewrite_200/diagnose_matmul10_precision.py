from pathlib import Path
import json,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path(__file__).resolve().parents[1];d=root/'finn_perchannel_a7'
m=ModelWrapper(str(d/'disagreement_before_target.onnx'))
x=np.load(root/'test_subset.npz')['x'][166:167]
ctx=execute_onnx(m,{m.graph.input[0].name:x},return_full_exec_context=True)
mul=next(n for n in m.graph.node if n.name=='Mul_13')
mm=m.find_consumer(mul.output[0]);assert mm.name=='MatMul_10'
vec=ctx[mul.input[0]][0,3,9,:].astype(np.float64)
w=m.get_initializer(mm.input[1])[:,171].astype(np.float64)
scale=float(m.get_initializer(mul.input[1]))
t=m.get_initializer(next(n for n in m.graph.node if n.name=='MultiThreshold_10').input[1])[171,16]
exact=float(np.dot(vec,w)*scale)
original=float(ctx['MatMul_10_out0'][0,3,9,171])
r={'scope':'one MatMul element on one image; float64 dot as higher-precision reference, not hardware result',
   'vector_length':len(vec),'scale_fp32':scale,'float64_dot_times_scale':exact,'threshold':float(t),
   'cpu_original_float32':original,'cpu_moved_float32':1284.505126953125,
   'float64_above_threshold':bool(exact>float(t))}
(d/'disagreement_matmul10_precision.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
