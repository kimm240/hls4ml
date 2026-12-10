import json,numpy as np
from pathlib import Path
from qonnx.core.modelwrapper import ModelWrapper
p=Path(__file__).resolve().parent
m=ModelWrapper(str(p/'disagreement_before_target.onnx'))
n=next(n for n in m.graph.node if n.name=='MultiThreshold_10')
d=json.loads((p/'disagreement_matmul10_threshold.json').read_text())
x=d['details'][0];channel=x['index'][-1]
thresholds=m.get_initializer(n.input[1])[channel]
idx=int(np.argmin(np.abs(thresholds-x['original_input'])))
t=float(thresholds[idx])
r={'scope':'one changed threshold element after one independently moved scalar multiplication',
   'channel':channel,'threshold_index':idx,'threshold':t,'original_input':x['original_input'],'moved_input':x['moved_input'],
   'original_quantized':x['original_quantized'],'moved_quantized':x['moved_quantized'],
   'threshold_between_inputs':x['original_input']<t<x['moved_input']}
(p/'disagreement_matmul10_boundary.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
