"""Normalize ONNX names, decompose classifier Gemm, then attempt hls4ml conversion."""
import json,time,traceback
from pathlib import Path
import numpy as np
import onnx
from onnx import helper,numpy_helper
import hls4ml
from hls4ml.model.layers import Constant
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path(__file__).resolve().parent.parent
work=root/'hls4ml_safe_names'
start=time.monotonic()
result={'status':'started','target':'xczu7ev-ffvc1156-2-e','clock_ns':10,'precision':'fixed<16,6>','reuse_factor':256,'scope':'hls4ml project generation; not HLS synthesis or FPGA execution'}
try:
 path=root/'hls4ml/model_channels_last.onnx'
 m=onnx.load(path)
 # Prefix every graph value beginning with a digit, consistently including
 # initializer, node input/output, and shape metadata.
 names={x.name for x in list(m.graph.initializer)+list(m.graph.input)+list(m.graph.output)+list(m.graph.value_info)}
 names.update(v for n in m.graph.node for v in list(n.input)+list(n.output) if v)
 rename={v:'safe_'+v for v in names if v[0].isdigit()}
 if len(set(rename.values()))!=len(rename) or set(rename.values()) & names:
  raise ValueError('safe name collision')
 for group in (m.graph.initializer,m.graph.input,m.graph.output,m.graph.value_info):
  for v in group:
   if v.name in rename:v.name=rename[v.name]
 for n in m.graph.node:
  for i,v in enumerate(n.input):
   if v in rename:n.input[i]=rename[v]
  for i,v in enumerate(n.output):
   if v in rename:n.output[i]=rename[v]
 print('renamed digit-leading graph values:',len(rename),flush=True)
 inits={x.name:x for x in m.graph.initializer}
 nodes=[];changed=0
 for i,node in enumerate(m.graph.node):
  if not node.name: node.name='generated_'+str(i)+'_'+node.op_type
  if node.op_type!='Gemm':nodes.append(node);continue
  attrs={a.name:helper.get_attribute_value(a) for a in node.attribute}
  if attrs.get('transA',0)!=0 or attrs.get('alpha',1.0)!=1.0 or attrs.get('beta',1.0)!=1.0 or len(node.input)!=3 or node.input[1] not in inits:raise ValueError(f'Unsupported Gemm {attrs}')
  w=numpy_helper.to_array(inits[node.input[1]])
  if attrs.get('transB',0):w=w.T
  weight=node.name+'_decomposed_weight';mid=node.name+'_matmul_output'
  vi=onnx.ValueInfoProto();vi.CopyFrom(m.graph.output[0]);vi.name=mid;m.graph.value_info.append(vi)
  m.graph.initializer.append(numpy_helper.from_array(np.ascontiguousarray(w),name=weight))
  nodes.append(helper.make_node('MatMul',[node.input[0],weight],[mid],name=node.name+'_matmul'))
  nodes.append(helper.make_node('Add',[mid,node.input[2]],list(node.output),name=node.name+'_bias_add'))
  changed+=1
 if changed!=1:raise ValueError(f'Expected 1 Gemm, got {changed}')
 del m.graph.node[:];m.graph.node.extend(nodes)
 used={x for node in m.graph.node for x in node.input}|{x.name for x in m.graph.output}
 keep=[x for x in m.graph.initializer if x.name in used]
 del m.graph.initializer[:];m.graph.initializer.extend(keep)
 onnx.checker.check_model(m)
 newpath=work/'model_decomposed.onnx';onnx.save(m,newpath)
 a=ModelWrapper(str(path));b=ModelWrapper(str(newpath))
 data=np.load(root/'test_subset.npz');reference=np.load(root/'test_cpu_outputs.npz')
 errors=[]
 for i in [0,79,159]:
  x=data['x'][i:i+1]
  y=execute_onnx(a,{a.graph.input[0].name:x})[a.graph.output[0].name]
  z=execute_onnx(b,{b.graph.input[0].name:x})[b.graph.output[0].name]
  fp=reference['logits'][i]
  errors.append({'index':i,'rewrite_max_abs':float(np.max(np.abs(y-z))),'onnx_reference_max_abs':float(np.max(np.abs(y.reshape(-1)-fp))),'top1_equal':bool(z.argmax()==fp.argmax())})
 result['onnx_checks']=errors
 if max(x['rewrite_max_abs'] for x in errors)>1e-4 or max(x['onnx_reference_max_abs'] for x in errors)>1e-3:raise ValueError('Graph equivalence smoke check failed')
 # Script-local workaround for inputless constants; no installed package modified.
 Constant.get_input_variable=lambda self,input_name=None:None
 m=onnx.shape_inference.infer_shapes(m)
 existing={v.name for v in list(m.graph.value_info)+list(m.graph.input)+list(m.graph.output)}
 m.graph.value_info.extend([helper.make_tensor_value_info(i.name,i.data_type,i.dims) for i in m.graph.initializer if i.name not in existing])
 cfg=hls4ml.utils.config_from_onnx_model(m,granularity='name',backend='Vitis',default_precision='fixed<16,6>',default_reuse_factor=256)
 h=hls4ml.converters.convert_from_onnx_model(m,output_dir=str(work/'generated'),project_name='eurosat_resnet18',backend='Vitis',hls_config=cfg,part=result['target'],clock_period=10)
 h.write()
 result.update(status='hls_generated',layers=len(list(h.get_layers())))
except Exception as e:
 result.update(status='failed',error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
 print(result['traceback'],flush=True)
result['elapsed_seconds']=time.monotonic()-start
(work/'conversion_result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2),flush=True)
