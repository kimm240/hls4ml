from pathlib import Path
import json,time
import numpy as np
import onnx.helper as oh
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_shapes import InferShapes
root=Path(__file__).resolve().parents[1];d=root/'finn_perchannel_a7'
x=np.load(root/'test_subset.npz')['x'][166:167]
model_path=d/'disagreement_before_target.onnx'
candidates=json.loads((d/'disagreement_target_candidates.json').read_text())
def run(m):return execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name].reshape(-1)
base=run(ModelWrapper(str(model_path)))
results=[]
for item in candidates:
 t=time.monotonic()
 m=ModelWrapper(str(model_path))
 n=next(n for n in m.graph.node if n.name==item['mul'])
 c=m.find_consumer(n.output[0]);assert c.name==item['matmul']
 scale=n.input[1];start=n.input[0];middle=n.output[0];end=c.output[0]
 shape=m.get_tensor_shape(end)
 if middle==c.input[0]: new_inputs=[start,c.input[1]]
 else:
  assert middle==c.input[1]
  new_inputs=[c.input[0],start]
 graph=m.graph;index=list(graph.node).index(n)
 mm=oh.make_node('MatMul',new_inputs,[middle],name=c.name)
 mul=oh.make_node('Mul',[middle,scale],[end],name=n.name)
 graph.node.insert(index,mm);graph.node.insert(index+1,mul)
 m.set_tensor_shape(middle,shape)
 graph.node.remove(n);graph.node.remove(c)
 m=m.transform(InferShapes())
 y=run(m)
 row={'mul':item['mul'],'matmul':item['matmul'],'scale':item['scale'],'top1':int(y.argmax()),'max_abs_from_base':float(np.max(np.abs(y-base))),'elapsed_s':time.monotonic()-t}
 results.append(row);print(json.dumps(row),flush=True)
r={'scope':'one sample; each scalar-mul move tested independently on the same pre-pass CPU QONNX graph',
   'sample_index':166,'base_top1':int(base.argmax()),'candidates':results}
(d/'disagreement_single_moves.json').write_text(json.dumps(r,indent=2)+'\n')
