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
 if name=='MoveScalarMulPastMatMul': break
 m=m.transform(getattr(sl,name)())
 for cleanup in ('RemoveIdentityOps','GiveUniqueNodeNames','GiveReadableTensorNames','InferDataTypes'):
  m=m.transform(getattr(sl,cleanup)())
candidates=[]
for node in m.graph.node:
 if node.op_type != 'Mul' or m.is_fork_node(node) or m.is_join_node(node):continue
 consumer=m.find_consumer(node.output[0])
 if consumer is None or consumer.op_type!='MatMul':continue
 scale=m.get_initializer(node.input[1])
 if scale is None or not all(x==1 for x in scale.shape):continue
 candidates.append({'mul':node.name,'matmul':consumer.name,'scale':float(scale.reshape(-1)[0]),
                    'input':node.input[0],'output':consumer.output[0]})
m.save(str(d/'disagreement_before_target.onnx'))
(d/'disagreement_target_candidates.json').write_text(json.dumps(candidates,indent=2)+'\n')
print(json.dumps(candidates,indent=2))
