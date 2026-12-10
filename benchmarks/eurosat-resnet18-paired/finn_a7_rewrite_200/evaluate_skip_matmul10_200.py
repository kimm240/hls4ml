"""Compare full held-out subset across fake quant, FINN streamlined and rewritten QONNX."""
import json,time,traceback
from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path(__file__).resolve().parent
out=root/'finn_perchannel_a7'
t=time.monotonic()
d={'status':'started','scope':'200 CPU QONNX examples; not RTL or FPGA execution'}
try:
 data=np.load(root/'test_subset.npz')
 fake=np.load(out/'fakequant_outputs.npz')
 assert np.array_equal(data['row_ids'],fake['row_ids'])
 base=ModelWrapper(str(out/'finn_estimates/intermediate_models/step_streamline.onnx'))
 rewritten=ModelWrapper(str(out/'rewritten_skip_matmul10_hash.onnx'))
 before=[];after=[]
 for i,x in enumerate(data['x']):
  x=x[None]
  before.append(execute_onnx(base,{base.graph.input[0].name:x})[base.graph.output[0].name].reshape(-1))
  after.append(execute_onnx(rewritten,{rewritten.graph.input[0].name:x})[rewritten.graph.output[0].name].reshape(-1))
  if (i+1)%10==0:print('completed',i+1,'of',len(data['x']),'elapsed',time.monotonic()-t,flush=True)
 before=np.stack(before);after=np.stack(after);orig=fake['logits'];labels=data['labels']
 np.savez_compressed(out/'rewrite_skip_200_outputs.npz',before=before,after=after,row_ids=data['row_ids'],labels=labels)
 d.update(status='completed',samples=len(labels),fakequant_correct=int((orig.argmax(1)==labels).sum()),before_correct=int((before.argmax(1)==labels).sum()),after_correct=int((after.argmax(1)==labels).sum()),top1_agreement_before_after=float(np.mean(before.argmax(1)==after.argmax(1))),top1_agreement_fake_after=float(np.mean(orig.argmax(1)==after.argmax(1))),max_abs_rewrite_error=float(np.max(np.abs(before-after))),mean_abs_rewrite_error=float(np.mean(np.abs(before-after))))
except Exception as e:d.update(status='failed',error=str(e),traceback=traceback.format_exc());print(d['traceback'],flush=True)
d['elapsed_seconds']=time.monotonic()-t
(out/'rewrite_skip_200_result.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2),flush=True)
