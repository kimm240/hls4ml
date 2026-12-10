from pathlib import Path
import json,time,traceback,re
import numpy as np,onnx,hls4ml
from onnx import helper
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from hls4ml.model.layers import Constant
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison');out=root/'hls4ml_fixed_names';out.mkdir(exist_ok=True);t=time.monotonic();r={'scope':'whole pretrained ResNet50, normalized value names, manual constant workaround, HLS generation only','target':'xczu7ev-ffvc1156-2-e','status':'started'}
try:
 m=onnx.load(root/'channels_last_decomposed.onnx');names={x.name for x in list(m.graph.initializer)+list(m.graph.input)+list(m.graph.output)+list(m.graph.value_info)};names.update(v for n in m.graph.node for v in list(n.input)+list(n.output) if v);rename={v:'safe_'+v for v in names if v and v[0].isdigit()};assert len(set(rename.values()))==len(rename) and not set(rename.values())&names
 for group in (m.graph.initializer,m.graph.input,m.graph.output,m.graph.value_info):
  for x in group:
   if x.name in rename:x.name=rename[x.name]
 for i,n in enumerate(m.graph.node):
  if not n.name:n.name=f'generated_{i}_{n.op_type}'
  for seq in (n.input,n.output):
   for j,name in enumerate(seq):
    if name in rename:seq[j]=rename[name]
 m=onnx.shape_inference.infer_shapes(m);existing={x.name for x in list(m.graph.value_info)+list(m.graph.input)+list(m.graph.output)};m.graph.value_info.extend([helper.make_tensor_value_info(i.name,i.data_type,i.dims) for i in m.graph.initializer if i.name not in existing]);onnx.save(m,out/'model_named.onnx');r['renamed_values']=len(rename)
 a=np.load(root/'input_and_reference.npz');q=ModelWrapper(str(out/'model_named.onnx'));y=execute_onnx(q,{q.graph.input[0].name:a['x']})[q.graph.output[0].name];r['reference_max_abs']=float(np.max(np.abs(y-a['logits'])));r['reference_top1_match']=bool(y.argmax()==a['logits'].argmax())
 if r['reference_max_abs']>0.001:raise ValueError('normalized graph failed CPU reference check')
 Constant.get_input_variable=lambda self,input_name=None:None
 cfg=hls4ml.utils.config_from_onnx_model(m,granularity='name',backend='Vitis',default_precision='fixed<16,6>',default_reuse_factor=256)
 h=hls4ml.converters.convert_from_onnx_model(m,output_dir=str(out/'generated'),project_name='resnet50',backend='Vitis',hls_config=cfg,part=r['target'],clock_period=10);h.write();s=(out/'generated/firmware/resnet50.cpp').read_text();r['onnx_convolutions']=sum(n.op_type=='Conv' for n in m.graph.node);r['generated_convolution_calls']=len(re.findall(r'nnet::(?:pointwise_)?conv_2d_',s));r['pooling_call']=next((ln.strip() for ln in s.splitlines() if 'global_pooling2d_' in ln),'missing');r['status']='generated' if r['onnx_convolutions']==r['generated_convolution_calls'] else 'invalid_missing_convolutions'
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc());print(r['traceback'],flush=True)
r['elapsed_seconds']=time.monotonic()-t;(out/'attempt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2),flush=True)
