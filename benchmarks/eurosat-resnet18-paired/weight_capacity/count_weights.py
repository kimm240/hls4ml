from pathlib import Path
import json
import onnx
from onnx import numpy_helper
root=Path(__file__).resolve().parents[2]
m=onnx.load(root/'model.onnx')
initializers={i.name:numpy_helper.to_array(i) for i in m.graph.initializer}
rows=[]
for n in m.graph.node:
 if n.op_type in ('Conv','Gemm'):
  w=initializers[n.input[1]]
  rows.append({'name':n.name,'op':n.op_type,'shape':list(w.shape),'elements':int(w.size)})
out={'scope':'uncompressed 8-bit representation of original Conv/Gemm weights only; not measured FPGA use',
     'layers':rows,'weight_elements':sum(x['elements'] for x in rows),
     'uncompressed_8bit_bytes':sum(x['elements'] for x in rows),
     'zcu104_bram18_count':624,'zcu104_uram_count':96,
     'nominal_bram_uram_bytes':(624*18*1024+96*288*1024)//8}
Path(__file__).with_name('result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
