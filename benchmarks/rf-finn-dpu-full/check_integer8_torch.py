import os,json,torch,numpy as np,torch.nn.functional as F
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
os.chdir('/home/user/ai-toolchain-benchmark-20261208');torch.set_num_threads(4)
m=ModelWrapper('rf/finn/rf_integer8_full.onnx');meta=json.load(open('rf/finn/rf_integer8_accuracy.json'));data=np.load('rf/heldout220.npz')
def t(n):return torch.from_numpy(m.get_initializer(n).copy())
def conv(x,n):
 v=F.conv2d(x,t(n+'_w'),padding=(0,1));return (v.unsqueeze(-1)>=t(n+'_th')[None,:,None,None,:]).sum(-1).float()-(128 if n.endswith('_c2') else 0)
def skip(x,n):return (x.unsqueeze(-1)>=t(n+'_skip_th')[None,:,None,None,:]).sum(-1).float()
def block(x,n):
 a=conv(x,n+'_c1');b=conv(a,n+'_c2');return (b+skip(x,n)).clamp(0,255)
for i,x in enumerate(data['x'][:10]):
 q=np.clip(np.rint(x[:,None,:]/meta['input_scale']),-128,127).astype(np.float32)[None,:,:,:];a=torch.from_numpy(q);a=conv(a,'head');a=block(a,'res1');a=block(a,'res2');z=a.flatten(1)@t('fc_weight')+t('fc_bias');r=execute_onnx(m,{'input':q})['output'];print(i,'max_error',float(np.max(abs(z.numpy()-r))))
