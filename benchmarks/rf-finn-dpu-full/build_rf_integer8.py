import os,sys,numpy as np,torch,onnx,json
from onnx import helper,TensorProto,numpy_helper
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.datatype import DataType
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.core.onnx_exec import execute_onnx
os.chdir('/home/user/ai-toolchain-benchmark-20261208')
s=open('rf/train.py').read().split('p=Path(__file__)')[0];exec(s,globals())
torch.set_num_threads(4); model=SmallRFResNet().eval();model.load_state_dict(torch.load('rf/small_rf_resnet.pt',map_location='cpu',weights_only=True)); sd=model.state_dict()
c=np.load('rf/calibration_samples.npz')['x']; data=np.load('rf/heldout220.npz'); print('cal shape',c.shape)
with torch.no_grad():
 x=torch.from_numpy(c); h=torch.relu(model.head(x)); a1=torch.relu(model.res1.conv1(h)); h1=model.res1(h); a2=torch.relu(model.res2.conv1(h1)); h2=model.res2(h1)
 arrays=[x,h,a1,h1,a2,h2]
 for i,a in enumerate(arrays):print('range',i,float(a.min()),float(a.max()))
# One shared scale for the residual identity paths; preserving sum representation.
si=float(np.quantile(abs(c),0.9999)/127)
sh=float(np.quantile(h.numpy(),0.9999)/255); sb1=float(np.quantile(h1.numpy(),0.9999)/255); sb2=float(np.quantile(h2.numpy(),0.9999)/255); ss=sb2
s1=float(np.quantile(a1.numpy(),0.9999)/255);s2=float(np.quantile(a2.numpy(),0.9999)/255)
print('scales',si,ss,s1,s2)
nodes=[]; inits=[]; dtype={}; shapes={'input':[1,2,1,128]}
def init(name,v,dt=None):
 v=np.asarray(v,dtype=np.float32);inits.append(numpy_helper.from_array(v,name));
 if dt:dtype[name]=dt
 return name
def conv(name,src,key,ins,outscale,signed=False):
 w=sd[key+'.weight'].numpy()[:,:,None,:];b=sd[key+'.bias'].numpy();sw=float(abs(w).max()/127); wi=np.clip(np.rint(w/sw),-127,127).astype(np.float32)
 init(name+'_w',wi,'INT8'); out=name+'_acc';nodes.append(helper.make_node('Conv',[src,name+'_w'],[out],name=name,kernel_shape=[1,3],group=1,pads=[0,1,0,1],strides=[1,1]));
 low=-128 if signed else 0;high=127 if signed else 255
 # integer input threshold for round(acc*scale + bias), then clipping
 k=np.arange(low+1,high+1,dtype=np.float64);th=np.ceil(((k[None,:]-0.5)*outscale-b[:,None])/(ins*sw)).astype(np.float32)
 init(name+'_th',th);out2=name+'_q';nodes.append(helper.make_node('MultiThreshold',[out,name+'_th'],[out2],name=name+'_mt',domain='finn.custom_op.general',out_dtype='INT8' if signed else 'UINT8',out_bias=float(low),out_scale=1.0));dtype[out2]='INT8' if signed else 'UINT8';return out2
def reluadd(name,a,b,si,so):
 init(name+'_skip_th',np.ceil((np.arange(1,256,dtype=np.float64)-0.5)*so/si).astype(np.float32)[None,:]);nodes.append(helper.make_node('MultiThreshold',[b,name+'_skip_th'],[name+'_skip'],name=name+'_skip_mt',domain='finn.custom_op.general',out_dtype='UINT8',out_bias=0.0,out_scale=1.0));dtype[name+'_skip']='UINT8';b=name+'_skip'
 nodes.append(helper.make_node('Add',[a,b],[name+'_sum'],name=name+'_add'));init(name+'_th',np.arange(1,256,dtype=np.float32)[None,:]);nodes.append(helper.make_node('MultiThreshold',[name+'_sum',name+'_th'],[name+'_out'],name=name+'_mt',domain='finn.custom_op.general',out_dtype='UINT8',out_bias=0.0,out_scale=1.0));dtype[name+'_out']='UINT8';return name+'_out'
h=conv('head','input','head',si,sh); a=conv('res1_c1',h,'res1.conv1',sh,s1);b=conv('res1_c2',a,'res1.conv2',s1,sb1,True);h=reluadd('res1',b,h,sh,sb1)
a=conv('res2_c1',h,'res2.conv1',sb1,s2);b=conv('res2_c2',a,'res2.conv2',s2,sb2,True);h=reluadd('res2',b,h,sb1,sb2)
nodes.append(helper.make_node('Flatten',[h],['flat'],name='flatten',axis=1)); w=sd['fc.weight'].numpy().T; sw=float(abs(w).max()/127);wi=np.clip(np.rint(w/sw),-127,127).astype(np.float32);init('fc_weight',np.repeat(wi,128,axis=0),'INT8');nodes.append(helper.make_node('MatMul',['flat','fc_weight'],['fc_acc'],name='fc_matmul'));bias=np.rint(sd['fc.bias'].numpy()/(ss*sw/128)).astype(np.float32);init('fc_bias',bias);nodes.append(helper.make_node('Add',['fc_acc','fc_bias'],['output'],name='fc_bias_add'))
g=helper.make_graph(nodes,'rf_integer',[helper.make_tensor_value_info('input',TensorProto.FLOAT,[1,2,1,128])],[helper.make_tensor_value_info('output',TensorProto.FLOAT,[1,11])],inits); proto=helper.make_model(g,opset_imports=[helper.make_opsetid('',13),helper.make_opsetid('finn.custom_op.general',1)]);proto.ir_version=10
m=ModelWrapper(proto);m.set_tensor_datatype('input',DataType['INT8']);
for n,dt in dtype.items():m.set_tensor_datatype(n,DataType[dt])
m=m.transform(InferShapes());m.save('rf/finn/rf_integer8_full.onnx');print('saved')
# Functional check against original FP32. Integer model output remains in accumulator units.
correct=agree=0; maxerr=0
for i,x in enumerate(data['x']):
 q=np.clip(np.rint(x[:,None,:]/si),-128,127).astype(np.float32)[None,:,:,:]
 z=execute_onnx(m,{'input':q})['output'][0];correct+=int(z.argmax()==data['y'][i]);agree+=int(z.argmax()==data['gold'][i].argmax());maxerr=max(maxerr,float(np.max(abs(z*(ss*sw/128)-data['gold'][i]))))
r={'samples':len(data['x']),'correct':correct,'float_agree':agree,'max_abs_logit_error':maxerr,'input_scale':si,'residual_scale':ss,'act1_scale':s1,'act2_scale':s2,'fc_output_scale':ss*sw/128};print(json.dumps(r));open('rf/finn/rf_integer8_accuracy.json','w').write(json.dumps(r,indent=2))
