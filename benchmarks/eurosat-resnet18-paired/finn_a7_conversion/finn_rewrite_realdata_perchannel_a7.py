"""Try established FINN fork and scalar-im2col rewrites on the EuroSAT graph."""
import json,time,traceback
from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.streamline.reorder import MoveLinearPastFork
from finn.transformation.streamline.move_scalar_mul_im2col import MoveScalarMulPastIm2Col
from finn.transformation.streamline import Streamline
root=Path(__file__).resolve().parent
out=root/'finn_perchannel_a7'
start=time.monotonic()
d={'status':'started','scope':'graph optimization, not end-to-end hardware validation'}
try:
 a=ModelWrapper(str(out/'finn_estimates/intermediate_models/step_streamline.onnx'))
 def counts(m):
  nodes=[n for n in m.graph.node if n.op_type in ('MatMul','Im2Col')]
  return {'total':len(nodes),'integer_inputs':sum(m.get_tensor_datatype(n.input[0]).is_integer() for n in nodes),'float_inputs':sum(str(m.get_tensor_datatype(n.input[0]))=='FLOAT32' for n in nodes)}
 d['before']=counts(a)
 b=a.transform(MoveLinearPastFork()).transform(Streamline())
 d['after_fork']=counts(b)
 b=b.transform(MoveScalarMulPastIm2Col()).transform(Streamline())
 d['after_im2col']=counts(b)
 b.save(str(out/'rewritten.onnx'))
 data=np.load(root/'test_subset.npz')
 checks=[]
 for i in [0,79,159]:
  x=data['x'][i:i+1]
  y=execute_onnx(a,{a.graph.input[0].name:x})[a.graph.output[0].name]
  z=execute_onnx(b,{b.graph.input[0].name:x})[b.graph.output[0].name]
  checks.append({'subset_index':i,'max_abs_error':float(np.max(np.abs(y-z))),'top1_equal':bool(y.argmax()==z.argmax())})
 d.update(status='rewritten_samples_compared',checks=checks)
except Exception as e:
 d.update(status='failed',error=str(e),traceback=traceback.format_exc())
 print(d['traceback'],flush=True)
d['elapsed_seconds']=time.monotonic()-start
(out/'rewrite_attempt.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2),flush=True)
