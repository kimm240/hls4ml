"""Decompose this ResNet-50 classifier Gemm into MatMul + Add, preserving weights."""
import json, time
from pathlib import Path
import numpy as np
import onnx
from onnx import helper, numpy_helper
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx

start=time.monotonic()
root=Path(__file__).resolve().parent
m=onnx.load(root/'channels_last.onnx')
inits={t.name:t for t in m.graph.initializer}
new_nodes=[]
changed=0
for i,n in enumerate(m.graph.node):
    if not n.name: n.name=f'generated_{i}_{n.op_type}'
    if n.op_type!='Gemm':
        new_nodes.append(n)
        continue
    attrs={a.name:helper.get_attribute_value(a) for a in n.attribute}
    if attrs.get('transA',0)!=0 or attrs.get('alpha',1.0)!=1.0 or attrs.get('beta',1.0)!=1.0 or len(n.input)!=3 or n.input[1] not in inits:
        raise ValueError(f'Unsupported Gemm attributes: {attrs}')
    w=numpy_helper.to_array(inits[n.input[1]])
    if attrs.get('transB',0): w=w.T
    wname=n.name+'_decomposed_weight'
    mid=n.name+'_matmul_output'
    vi=onnx.ValueInfoProto(); vi.CopyFrom(m.graph.output[0]); vi.name=mid; m.graph.value_info.append(vi)
    m.graph.initializer.append(numpy_helper.from_array(np.ascontiguousarray(w),name=wname))
    new_nodes.append(helper.make_node('MatMul',[n.input[0],wname],[mid],name=n.name+'_matmul'))
    new_nodes.append(helper.make_node('Add',[mid,n.input[2]],list(n.output),name=n.name+'_bias_add'))
    changed+=1
if changed!=1: raise ValueError(f'Expected one classifier Gemm, found {changed}')
del m.graph.node[:]
m.graph.node.extend(new_nodes)
used={name for node in m.graph.node for name in node.input} | {v.name for v in m.graph.output}
kept=[t for t in m.graph.initializer if t.name in used]
del m.graph.initializer[:]
m.graph.initializer.extend(kept)
onnx.checker.check_model(m)
out=root/'channels_last_decomposed.onnx'
onnx.save(m,out)
a=ModelWrapper(str(root/'channels_last.onnx'))
b=ModelWrapper(str(out))
x=np.load(root/'input_and_reference.npz')['x']
y=execute_onnx(a,{a.graph.input[0].name:x})[a.graph.output[0].name]
z=execute_onnx(b,{b.graph.input[0].name:x})[b.graph.output[0].name]
diff=float(np.max(np.abs(y-z)))
result={'changed_gemm':changed,'input':'existing synthetic float32 fixture','max_abs_diff':diff,'top1_equal':bool(np.argmax(y)==np.argmax(z)),'elapsed_seconds':time.monotonic()-start}
(root/'hls4ml/gemm_rewrite_check.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result),flush=True)
np.testing.assert_allclose(y,z,rtol=1e-5,atol=1e-5)
