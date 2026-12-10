from pathlib import Path
import json, numpy as np, onnx, onnxruntime as ort
from onnx import helper, TensorProto
root=Path(__file__).resolve().parents[2]
model=onnx.load(root/'model.onnx')
nodes=[n for n in model.graph.node if n.op_type in ('Conv','Relu','Add','MaxPool','GlobalAveragePool','Gemm')]
existing={o.name for o in model.graph.output}
for n in nodes:
 for name in n.output:
  if name not in existing:
   model.graph.output.append(helper.make_tensor_value_info(name,TensorProto.FLOAT,None))
so=ort.SessionOptions()
so.intra_op_num_threads=2
session=ort.InferenceSession(model.SerializeToString(),so,providers=['CPUExecutionProvider'])
x=np.load(root/'test_subset.npz')['x']
names=[o.name for o in session.get_outputs()]
reports=[]
for index in (0,79,159):
 outputs=session.run(names,{session.get_inputs()[0].name:x[index:index+1]})
 item={'index':index,'nodes':[]}
 for n in nodes:
  for name in n.output:
   arr=outputs[names.index(name)]
   item['nodes'].append({'node':n.name,'op':n.op_type,'output':name,'min':float(arr.min()),'max':float(arr.max()),'fraction_outside_fixed16_6':float(((arr < -32)|(arr >= 32)).mean()),'count':int(arr.size)})
 reports.append(item)
out={'scope':'FP32 original ONNX intermediate ranges; not a bit-accurate HLS trace','range_fixed16_6':[-32,32],'samples':reports}
Path(__file__).with_name('ranges.json').write_text(json.dumps(out,indent=2)+'\n')
for s in reports:
 outside=[v for v in s['nodes'] if v['fraction_outside_fixed16_6']>0]
 print('index',s['index'],'layers_with_outside',len(outside),'of',len(s['nodes']))
 for v in outside[:12]: print(v['op'],v['node'],round(v['min'],4),round(v['max'],4),round(v['fraction_outside_fixed16_6'],6))
