from pathlib import Path
import json,numpy as np,onnx.helper as oh
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_shapes import InferShapes
root=Path(__file__).resolve().parents[1];d=root/'finn_perchannel_a7'
x=np.load(root/'test_subset.npz')['x'][166:167]
path=d/'disagreement_before_target.onnx'
a=ModelWrapper(str(path));b=ModelWrapper(str(path))
n=next(n for n in b.graph.node if n.name=='Mul_13')
c=b.find_consumer(n.output[0]);assert c.name=='MatMul_10'
scale=n.input[1];start=n.input[0];middle=n.output[0];end=c.output[0]
shape=b.get_tensor_shape(end);ins=[start,c.input[1]] if middle==c.input[0] else [c.input[0],start]
g=b.graph;idx=list(g.node).index(n)
g.node.insert(idx,oh.make_node('MatMul',ins,[middle],name=c.name))
g.node.insert(idx+1,oh.make_node('Mul',[middle,scale],[end],name=n.name))
b.set_tensor_shape(middle,shape);g.node.remove(n);g.node.remove(c)
b=b.transform(InferShapes())
def run(m):return execute_onnx(m,{m.graph.input[0].name:x},return_full_exec_context=True)
ca=run(a);cb=run(b)
rows=[]
for node in a.graph.node:
 for out in node.output:
  if out==middle or out not in ca or out not in cb:continue
  av,bv=ca[out],cb[out]
  if not isinstance(av,np.ndarray) or not isinstance(bv,np.ndarray) or av.shape!=bv.shape:continue
  if av.dtype.kind not in 'fiu' or bv.dtype.kind not in 'fiu':continue
  err=np.abs(av.astype(np.float64)-bv.astype(np.float64))
  if np.any(err):
   rows.append({'node':node.name,'op':node.op_type,'tensor':out,'shape':list(av.shape),
                'max_abs':float(err.max()),'different_values':int(np.count_nonzero(err))})
threshold=next(node for node in a.graph.node if node.name=='MultiThreshold_10')
orig_t=ca[threshold.output[0]]; moved_t=cb[threshold.output[0]]
changed=np.argwhere(orig_t!=moved_t)
threshold_details=[]
values=ca[threshold.input[1]]
for ind in changed[:5]:
 key=tuple(int(z) for z in ind)
 threshold_details.append({'index':list(key),'original_quantized':float(orig_t[key]),'moved_quantized':float(moved_t[key]),
  'original_input':float(ca[threshold.input[0]][key]),'moved_input':float(cb[threshold.input[0]][key])})
Path(d/'disagreement_matmul10_threshold.json').write_text(json.dumps({'threshold_node':threshold.name,'threshold_shape':list(values.shape),'details':threshold_details},indent=2)+'\n')
r={'scope':'one input, independently moved Mul_13 across MatMul_10; CPU QONNX intermediates; changed-name middle tensor omitted',
   'sample_index':166,'mul':n.name,'matmul':c.name,'output_tensor':end,'changed_tensors':rows}
(d/'disagreement_matmul10_intermediates.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'count':len(rows),'first_12':rows[:12]},indent=2))
