from pathlib import Path
import json
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.streamline.reorder import MoveLinearPastFork
from finn.transformation.streamline.move_scalar_mul_im2col import MoveScalarMulPastIm2Col
from finn.transformation.streamline import Streamline
root=Path(__file__).resolve().parents[1]
d=root/'finn_perchannel_a7'
x=np.load(root/'test_subset.npz')['x'][166:167]
m=ModelWrapper(str(d/'finn_estimates/intermediate_models/step_streamline.onnx'))
def run(m):
 return execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name].reshape(-1)
orig=run(m)
fork=m.transform(MoveLinearPastFork())
fork_only=run(fork)
fork=fork.transform(Streamline())
fork_streamline=run(fork)
final=fork.transform(MoveScalarMulPastIm2Col()).transform(Streamline())
out=run(final)
results={}
for name,v in [('fork_only',fork_only),('fork_streamline',fork_streamline),('final',out)]:
 results[name]={'top1':int(v.argmax()),'max_abs_from_base':float(np.max(np.abs(v-orig))),'logits':v.tolist()}
r={'scope':'one disagreeing sample; CPU QONNX stage isolation, no RTL','sample_index':166,'baseline_top1':int(orig.argmax()),'baseline_logits':orig.tolist(),'stages':results}
(d/'rewrite_200_disagreement_stages.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
