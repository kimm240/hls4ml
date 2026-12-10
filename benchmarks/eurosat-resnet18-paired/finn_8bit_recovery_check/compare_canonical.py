from pathlib import Path
from onnx import numpy_helper
import onnx,json,hashlib
here=Path(__file__).resolve().parent
a=onnx.load(here.parent/'pool_rewritten_hw/converted.onnx')
b=onnx.load(here/'pool_rewritten_hw/converted.onnx')
def canon(m):
 ids={v.name:'input:'+str(i) for i,v in enumerate(m.graph.input)}
 ids.update({v.name:'init:'+v.name for v in m.graph.initializer})
 for i,n in enumerate(m.graph.node):
  for j,name in enumerate(n.output):ids[name]=f'node:{i}:{j}'
 def ident(s):return ids.get(s,'unresolved:'+s) if s else ''
 def attrs(n):return {x.name:hashlib.sha256(x.SerializeToString(deterministic=True)).hexdigest() for x in n.attribute}
 return [{'name':n.name,'op':n.op_type,'domain':n.domain,'inputs':[ident(x) for x in n.input],
          'outputs':len(n.output),'attrs':attrs(n)} for n in m.graph.node]
x,y=canon(a),canon(b)
changes=[{'index':i,'name_left':u['name'],'name_right':v['name'],'fields':[k for k in u if u[k]!=v[k]]} for i,(u,v) in enumerate(zip(x,y)) if u!=v]
initializers=lambda m:{i.name:hashlib.sha256(numpy_helper.to_array(i).tobytes()).hexdigest() for i in m.graph.initializer}
r={'scope':'canonical graph-structure comparison of regenerated 8-bit graphs; not overwritten original nor numerical execution',
   'same_node_count':len(x)==len(y),'nodes_left':len(x),'nodes_right':len(y),
   'node_differences':changes,'initializers_equal':initializers(a)==initializers(b)}
(here/'canonical_comparison.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
