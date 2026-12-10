import json,time,traceback
from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.fpgadataflow.convert_to_hw_layers import InferGlobalAccPoolLayer
from finn.transformation.streamline.reorder import MoveScalarLinearPastInvariants,MoveScalarMulPastMatMul
from finn.transformation.streamline import Streamline
root=Path(__file__).resolve().parent
out=root/'finn_perchannel_a7'
start=time.monotonic()
d={'status':'started','scope':'experimental pool scale reordering; sample verification required'}
try:
 a=ModelWrapper(str(out/'rewritten.onnx'))
 b=a.transform(InferGlobalAccPoolLayer())
 b=b.transform(MoveScalarLinearPastInvariants())
 b=b.transform(MoveScalarMulPastMatMul())
 b=b.transform(Streamline())
 b.save(str(out/'pool_rewritten.onnx'))
 nodes=list(b.graph.node)
 d['final_nodes']=[{'name':n.name,'op':n.op_type,'input_dtype':str(b.get_tensor_datatype(n.input[0]))} for n in nodes[-10:]]
 data=np.load(root/'test_subset.npz')
 checks=[]
 for i in [0,79,159]:
  x=data['x'][i:i+1]
  y=execute_onnx(a,{a.graph.input[0].name:x})[a.graph.output[0].name]
  z=execute_onnx(b,{b.graph.input[0].name:x})[b.graph.output[0].name]
  checks.append({'subset_index':i,'max_abs_error':float(np.max(np.abs(y-z))),'top1_equal':bool(y.argmax()==z.argmax())})
 d.update(status='rewritten_samples_compared',checks=checks)
except Exception as e:
 d.update(status='failed',error=str(e),traceback=traceback.format_exc());print(d['traceback'],flush=True)
d['elapsed_seconds']=time.monotonic()-start
(out/'pool_rewrite_attempt.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2),flush=True)
