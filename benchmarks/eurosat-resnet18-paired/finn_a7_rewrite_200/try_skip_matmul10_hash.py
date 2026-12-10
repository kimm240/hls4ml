from pathlib import Path
import inspect,json,time,traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
import finn.transformation.streamline as sl
import finn.transformation.streamline.reorder as reorder
from finn.transformation.streamline.reorder import MoveLinearPastFork
root=Path(__file__).resolve().parents[1];d=root/'finn_perchannel_a7'
r={'status':'started','scope':'experimental skip of a single scalar-move node; CPU sample and hardware-lowering only'}
t=time.monotonic()
reference=ModelWrapper(str(d/'disagreement_before_target.onnx'))
original=next(n for n in reference.graph.node if n.name=='MatMul_10')
target_weight=reference.get_initializer(original.input[1]).copy()
def target_is_same(model,node):
 for inp in node.input:
  weight=model.get_initializer(inp)
  if weight is not None and weight.shape==target_weight.shape and np.array_equal(weight,target_weight):return True
 return False
try:
 src=inspect.getsource(reorder.MoveScalarMulPastMatMul).replace('class MoveScalarMulPastMatMul(', 'class SelectiveMoveScalarMulPastMatMul(')
 old='consumer is not None and consumer.op_type == "MatMul":'
 new='consumer is not None and consumer.op_type == "MatMul" and not target_is_same(model, consumer):'
 assert src.count(old)==1
 src=src.replace(old,new)
 env=dict(vars(reorder));env['target_is_same']=target_is_same;exec(src,env)
 Selective=env['SelectiveMoveScalarMulPastMatMul']
 passes=['ConvertSubToAdd','ConvertDivToMul','BatchNormToAffine','ConvertSignToThres','MoveMulPastMaxPool','AbsorbScalarBiasIntoMultiThreshold','MoveScalarLinearPastInvariants','MoveScalarMulPastIm2Col','MoveAddPastMul','MoveScalarAddPastMatMul','MoveAddPastConv','MoveScalarMulPastMatMul','MoveScalarMulPastConv','MoveAddPastMul','CollapseRepeatedAdd','CollapseRepeatedMul','MoveMulPastMaxPool','AbsorbAddIntoMultiThreshold','FactorOutMulSignMagnitude','AbsorbMulIntoMultiThreshold','Absorb1BitMulIntoMatMul','Absorb1BitMulIntoConv']
 def streamline(m):
  for name in passes:
   m=m.transform(Selective() if name=='MoveScalarMulPastMatMul' else getattr(sl,name)())
   matches=[n for n in m.graph.node if n.op_type=='MatMul' and target_is_same(m,n)]
   print('TRACE',name,len(matches),[(n.name,(m.find_producer(n.input[0]).op_type if m.find_producer(n.input[0]) else 'none')) for n in matches],flush=True)
   for cleanup in ('RemoveIdentityOps','GiveUniqueNodeNames','GiveReadableTensorNames','InferDataTypes'):m=m.transform(getattr(sl,cleanup)())
  return m
 m=ModelWrapper(str(d/'finn_estimates/intermediate_models/step_streamline.onnx'))
 x=np.load(root/'test_subset.npz')['x'][166:167]
 def run(g):return execute_onnx(g,{g.graph.input[0].name:x})[g.graph.output[0].name].reshape(-1)
 original=run(m)
 m=m.transform(MoveLinearPastFork());m=streamline(m)
 m=m.transform(sl.MoveScalarMulPastIm2Col());m=streamline(m)
 moved=run(m)
 m.save(str(d/'rewritten_skip_matmul10_hash.onnx'))
 r.update(status='rewritten',baseline_top1=int(original.argmax()),skip_top1=int(moved.argmax()),max_abs_diff=float(np.max(np.abs(moved-original))))
except Exception as exc:
 r.update(status='failed',error=str(exc),traceback=traceback.format_exc())
r['elapsed_seconds']=time.monotonic()-t
(d/'skip_matmul10_hash_attempt.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
