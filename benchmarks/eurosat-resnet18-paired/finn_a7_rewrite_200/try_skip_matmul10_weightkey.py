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
try:
 src=inspect.getsource(reorder.MoveScalarMulPastMatMul).replace('class MoveScalarMulPastMatMul(', 'class SelectiveMoveScalarMulPastMatMul(')
 old='consumer is not None and consumer.op_type == "MatMul":'
 new='consumer is not None and consumer.op_type == "MatMul" and "MatMul_10_param0" not in consumer.input:'
 assert src.count(old)==1
 src=src.replace(old,new)
 env=dict(vars(reorder));exec(src,env)
 Selective=env['SelectiveMoveScalarMulPastMatMul']
 passes=['ConvertSubToAdd','ConvertDivToMul','BatchNormToAffine','ConvertSignToThres','MoveMulPastMaxPool','AbsorbScalarBiasIntoMultiThreshold','MoveScalarLinearPastInvariants','MoveScalarMulPastIm2Col','MoveAddPastMul','MoveScalarAddPastMatMul','MoveAddPastConv','MoveScalarMulPastMatMul','MoveScalarMulPastConv','MoveAddPastMul','CollapseRepeatedAdd','CollapseRepeatedMul','MoveMulPastMaxPool','AbsorbAddIntoMultiThreshold','FactorOutMulSignMagnitude','AbsorbMulIntoMultiThreshold','Absorb1BitMulIntoMatMul','Absorb1BitMulIntoConv']
 def streamline(m):
  for name in passes:
   m=m.transform(Selective() if name=='MoveScalarMulPastMatMul' else getattr(sl,name)())
   target=next((n for n in m.graph.node if n.op_type=='MatMul' and 'MatMul_10_param0' in n.input),None)
   if target is not None:
    prod=m.find_producer(target.input[0])
    print('TRACE',name,target.name,target.input[0],prod.op_type if prod else 'none',flush=True)
   for cleanup in ('RemoveIdentityOps','GiveUniqueNodeNames','GiveReadableTensorNames','InferDataTypes'):m=m.transform(getattr(sl,cleanup)())
  return m
 m=ModelWrapper(str(d/'finn_estimates/intermediate_models/step_streamline.onnx'))
 x=np.load(root/'test_subset.npz')['x'][166:167]
 def run(g):return execute_onnx(g,{g.graph.input[0].name:x})[g.graph.output[0].name].reshape(-1)
 original=run(m)
 m=m.transform(MoveLinearPastFork());m=streamline(m)
 m=m.transform(sl.MoveScalarMulPastIm2Col());m=streamline(m)
 moved=run(m)
 m.save(str(d/'rewritten_skip_matmul10_weightkey.onnx'))
 r.update(status='rewritten',baseline_top1=int(original.argmax()),skip_top1=int(moved.argmax()),max_abs_diff=float(np.max(np.abs(moved-original))))
except Exception as exc:
 r.update(status='failed',error=str(exc),traceback=traceback.format_exc())
r['elapsed_seconds']=time.monotonic()-t
(d/'skip_matmul10_weightkey_attempt.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
