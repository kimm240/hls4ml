from pathlib import Path
import hashlib,json
import onnx
from onnx import numpy_helper
here=Path(__file__).resolve().parent
a=onnx.load(here.parent/'pool_rewritten_hw/converted.onnx')
b=onnx.load(here/'pool_rewritten_hw/converted.onnx')
def digest(x):return hashlib.sha256(x).hexdigest()
def nodes(m):
 return {n.name:digest(n.SerializeToString(deterministic=True)) for n in m.graph.node}
def inits(m):
 return {x.name:{'shape':list(x.dims),'dtype':x.data_type,'value_sha256':digest(numpy_helper.to_array(x).tobytes())} for x in m.graph.initializer}
na,nb=nodes(a),nodes(b); ia,ib=inits(a),inits(b)
def differences(x,y):
 return {'left_only':sorted(set(x)-set(y)),'right_only':sorted(set(y)-set(x)),
         'changed':sorted(k for k in set(x)&set(y) if x[k]!=y[k])}
d={'scope':'compare current overwritten 8-bit converted graph vs independently regenerated current-source graph; not original overwritten bytes or execution equivalence',
   'nodes':differences(na,nb),'initializers':differences(ia,ib),
   'node_order_equal':[n.name for n in a.graph.node]==[n.name for n in b.graph.node],
   'io_equal':([i.name for i in a.graph.input]==[i.name for i in b.graph.input] and [o.name for o in a.graph.output]==[o.name for o in b.graph.output])}
(here/'comparison.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2))
