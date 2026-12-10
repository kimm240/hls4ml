from pathlib import Path
import json
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
root=Path(__file__).resolve().parents[1]
m=ModelWrapper(str(root/'pool_continued_lowpe/intermediate_models/step_apply_folding_config.onnx'))
rows=[]
for n in m.graph.node:
 if n.op_type.startswith('MVAU'):
  op=getCustomOp(n)
  shape=op.get_folded_input_shape(1)
  dtype=op.get_input_datatype(1)
  bitcount=int(np.prod(shape))*dtype.bitwidth()
  assert bitcount%8==0
  rows.append({'name':n.name,'weight_stream_shape':[int(x) for x in shape],
               'weight_dtype':str(dtype),'stream_bytes_per_inference':bitcount//8})
s=sum(x['stream_bytes_per_inference'] for x in rows)
assert len(rows)==21
result={'scope':'hypothetical external source per MVAU weight stream, no caching/reuse, not DDR measurement',
        'layers':rows,'total_bytes_per_inference':s,'reference_finn_estimated_fps':2.5420723136193253,
        'bytes_per_second_at_reference_fps':s*2.5420723136193253}
Path(__file__).with_name('result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
