from pathlib import Path
import json
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
import finn.transformation.streamline as sl
from finn.transformation.streamline.reorder import MoveLinearPastFork
root=Path(__file__).resolve().parents[1];d=root/'finn_perchannel_a7'
x=np.load(root/'test_subset.npz')['x'][166:167]
m=ModelWrapper(str(d/'finn_estimates/intermediate_models/step_streamline.onnx'))
m=m.transform(MoveLinearPastFork())
def run():return execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name].reshape(-1)
base=run()
passes=['ConvertSubToAdd','ConvertDivToMul','BatchNormToAffine','ConvertSignToThres','MoveMulPastMaxPool','AbsorbScalarBiasIntoMultiThreshold','MoveScalarLinearPastInvariants','MoveScalarMulPastIm2Col','MoveAddPastMul','MoveScalarAddPastMatMul','MoveAddPastConv','MoveScalarMulPastMatMul']
r={'scope':'one sample CPU QONNX; isolate pass from post-pass cleanup','sample_index':166,'baseline_top1':int(base.argmax())}
for name in passes:
 m=m.transform(getattr(sl,name)())
 if name=='MoveScalarMulPastMatMul':
  y=run();r['before_cleanup']={'top1':int(y.argmax()),'max_abs_from_baseline':float(np.max(np.abs(y-base)))}
 for cleanup in ('RemoveIdentityOps','GiveUniqueNodeNames','GiveReadableTensorNames','InferDataTypes'):
  m=m.transform(getattr(sl,cleanup)())
 if name=='MoveScalarMulPastMatMul':
  y=run();r['after_cleanup']={'top1':int(y.argmax()),'max_abs_from_baseline':float(np.max(np.abs(y-base)))}
(d/'disagreement_target_pass.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
