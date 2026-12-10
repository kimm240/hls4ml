from pathlib import Path
import json,hashlib,time,traceback
import numpy as np,onnx,onnxruntime as ort
from onnx import helper,numpy_helper
p=Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube');t=time.monotonic();r={'scope':'exact FP32 ONNX ConvTranspose 2x2 stride-2 to Conv1x1+reshape+transpose rewrite; CPU validation only','status':'started'}
try:
 m=onnx.shape_inference.infer_shapes(onnx.load(p/'smallcloudnet_clean.onnx'));shapes={v.name:[d.dim_value for d in v.type.tensor_type.shape.dim] for v in list(m.graph.input)+list(m.graph.output)+list(m.graph.value_info)};ini={v.name:v for v in m.graph.initializer};new=[];changed=[]
 for i,n in enumerate(m.graph.node):
  if n.op_type!='ConvTranspose':new.append(n);continue
  attrs={a.name:helper.get_attribute_value(a) for a in n.attribute};assert attrs.get('group',1)==1 and attrs.get('strides',[1,1])==[2,2] and attrs.get('dilations',[1,1])==[1,1] and attrs.get('pads',[0,0,0,0])==[0,0,0,0] and attrs.get('output_padding',[0,0])==[0,0] and len(n.input)==3
  weight=numpy_helper.to_array(ini[n.input[1]]);bias=numpy_helper.to_array(ini[n.input[2]]);N,cin,H,W=shapes[n.input[0]];assert N==1 and weight.shape==(cin,len(bias),2,2);cout=len(bias);prefix=f'rewrite_deconv_{i}';w=np.transpose(weight,(1,2,3,0)).reshape(cout*4,cin,1,1).copy();bb=np.repeat(bias,4).copy()
  for name,arr in [(prefix+'_w',w),(prefix+'_b',bb),(prefix+'_shape1',np.array([1,cout,2,2,H,W],np.int64)),(prefix+'_shape2',np.array([1,cout,H*2,W*2],np.int64))]:m.graph.initializer.append(numpy_helper.from_array(arr,name))
  new.extend([helper.make_node('Conv',[n.input[0],prefix+'_w',prefix+'_b'],[prefix+'_conv'],name=prefix+'_conv',kernel_shape=[1,1],strides=[1,1],pads=[0,0,0,0],dilations=[1,1],group=1),helper.make_node('Reshape',[prefix+'_conv',prefix+'_shape1'],[prefix+'_r1'],name=prefix+'_r1'),helper.make_node('Transpose',[prefix+'_r1'],[prefix+'_t'],name=prefix+'_transpose',perm=[0,1,4,2,5,3]),helper.make_node('Reshape',[prefix+'_t',prefix+'_shape2'],list(n.output),name=prefix+'_r2')]);changed.append(n.name)
 del m.graph.node[:];m.graph.node.extend(new);m=onnx.shape_inference.infer_shapes(m);onnx.checker.check_model(m);target=p/'smallcloudnet_deconv_rewritten.onnx';onnx.save(m,target);assert len(changed)==2
 o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1;a=ort.InferenceSession(str(p/'smallcloudnet_32_fp32.onnx'),sess_options=o,providers=['CPUExecutionProvider']);b=ort.InferenceSession(str(target),sess_options=o,providers=['CPUExecutionProvider']);syn=np.load(p/'synthetic_32_fixture.npz')['input'];batch=np.load(p/'cloudsen_real_batch_32.npz')['input'][4:];checks=[]
 for i,x in enumerate([syn]+[v[None] for v in batch]):
  x=np.ascontiguousarray(x);y=a.run(None,{a.get_inputs()[0].name:x})[0];z=b.run(None,{b.get_inputs()[0].name:x})[0];checks.append({'index':i,'max_abs':float(np.max(np.abs(y-z))),'pixel_argmax_agreement':float((y.argmax(1)==z.argmax(1)).mean())})
 r.update(status='verified_cpu' if max(c['max_abs'] for c in checks)<1e-4 else 'mismatch',changed=changed,checks=checks,sha256=hashlib.sha256(target.read_bytes()).hexdigest())
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc());print(r['traceback'],flush=True)
r['elapsed_seconds']=time.monotonic()-t;(p/'deconv_rewrite_result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2),flush=True)
