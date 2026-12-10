import onnx
from hls4ml.converters.onnx_to_hls import parse_onnx_model
for path in ('hls4ml/model_decomposed.onnx','hls4ml_safe_names/model_decomposed.onnx'):
 m=onnx.shape_inference.infer_shapes(onnx.load(path))
 from onnx import helper
 existing={v.name for v in list(m.graph.value_info)+list(m.graph.input)+list(m.graph.output)}
 m.graph.value_info.extend([helper.make_tensor_value_info(i.name,i.data_type,i.dims) for i in m.graph.initializer if i.name not in existing])
 layers,_,_=parse_onnx_model(m)
 byname={n['name']:n for n in layers}
 print('MODEL',path)
 for n in layers:
  if n['class_name']=='Conv':
   print(n['name'],'inputs',n['inputs'],'weight matched',n['inputs'][1] in byname,'bias matched',n['inputs'][2] in byname)
