from pathlib import Path
import json,time
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
import finn.transformation.streamline as sl
from finn.transformation.streamline.reorder import MoveLinearPastFork
root=Path(__file__).resolve().parents[1];d=root/'finn_perchannel_a7'
x=np.load(root/'test_subset.npz')['x'][166:167]
m=ModelWrapper(str(d/'finn_estimates/intermediate_models/step_streamline.onnx'))
m=m.transform(MoveLinearPastFork())
def run(m):return execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name].reshape(-1)
before=run(m)
passes=['ConvertSubToAdd','ConvertDivToMul','BatchNormToAffine','ConvertSignToThres','MoveMulPastMaxPool','AbsorbScalarBiasIntoMultiThreshold','MoveScalarLinearPastInvariants','MoveScalarMulPastIm2Col','MoveAddPastMul','MoveScalarAddPastMatMul','MoveAddPastConv','MoveScalarMulPastMatMul','MoveScalarMulPastConv','MoveAddPastMul','CollapseRepeatedAdd','CollapseRepeatedMul','MoveMulPastMaxPool','AbsorbAddIntoMultiThreshold','FactorOutMulSignMagnitude','AbsorbMulIntoMultiThreshold','Absorb1BitMulIntoMatMul','Absorb1BitMulIntoConv']
rows=[]
for name in passes:
 t=time.monotonic()
 m=m.transform(getattr(sl,name)())
 for cleanup in ('RemoveIdentityOps','GiveUniqueNodeNames','GiveReadableTensorNames','InferDataTypes'):
  m=m.transform(getattr(sl,cleanup)())
 out=run(m)
 row={'pass':name,'top1':int(out.argmax()),'max_abs_from_fork':float(np.max(np.abs(out-before))),'elapsed_s':time.monotonic()-t}
 rows.append(row);print(json.dumps(row),flush=True)
 if row['top1']!=int(before.argmax()):break
r={'scope':'single-sample CPU QONNX, stop at first top1 change; pass plus standard cleanup','baseline_top1':int(before.argmax()),'rows':rows}
(d/'disagreement_passes.json').write_text(json.dumps(r,indent=2)+'\n')
