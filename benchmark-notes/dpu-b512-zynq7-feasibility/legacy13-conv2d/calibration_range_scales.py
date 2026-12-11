import os, time, numpy as np, torch
from torch import nn
from pytorch_nndct.apis import torch_quantizer
from nndct_shared.utils import set_option_value
set_option_value("nndct_equalization", False)
set_option_value("nndct_param_corr", False)

class Residual(nn.Module):
 def __init__(self):
  super(Residual,self).__init__()
  self.conv1=nn.Conv2d(8,8,(1,3),padding=(0,1))
  self.conv2=nn.Conv2d(8,8,(1,3),padding=(0,1))
 def forward(self,x):
  return torch.relu(self.conv2(torch.relu(self.conv1(x)))+x)
class SmallRFResNet(nn.Module):
 def __init__(self):
  super(SmallRFResNet,self).__init__()
  self.head=nn.Conv2d(2,8,(1,3),padding=(0,1))
  self.res1=Residual();self.res2=Residual();self.fc=nn.Linear(8,11)
 def forward(self,x):
  x=torch.relu(self.head(x));x=self.res1(x);x=self.res2(x)
  return self.fc(x.mean(dim=(2,3)))

torch.set_num_threads(4)
p='/work/rf/'
weights=np.load(p+'legacy13_rf_original_weights.npz')
model=SmallRFResNet().eval()
st=model.state_dict()
for name in st:
 a=weights[name]
 if a.ndim==3:a=a[:,:,None,:]
 assert tuple(a.shape)==tuple(st[name].shape),name
 st[name]=torch.from_numpy(a.copy())
model.load_state_dict(st)
ref=np.load(p+'legacy13_rf_fp32_reference.npz')
x=ref['x'].astype(np.float32)
with torch.no_grad():
 y=np.concatenate([model(torch.from_numpy(row[None,:,None,:])).numpy() for row in x],axis=0)
diff=float(np.max(np.abs(y-ref['y'])))
print('FLOAT_EQUIVALENCE samples={} outputs={} max_abs_error={}'.format(len(x),y.size,diff),flush=True)
assert diff<1e-5
cal=np.load(p+'calibration_samples.npz')['x'].astype(np.float32)
inp=torch.from_numpy(cal[:1,:,None,:])
out=p+'vitis_ai/legacy13_conv2d_calib_range_scales_20261211';os.makedirs(out,exist_ok=True)
t=time.monotonic()
quant=torch_quantizer('calib',model,(inp,),output_dir=out,device=torch.device('cpu'))
with torch.no_grad():
 for row in cal:quant.quant_model(torch.from_numpy(row[None,:,None,:]))
quant.export_quant_config()
import json, math
config_path=out+'/quant_info.json'
with open(config_path) as f: config=json.load(f)
keys=list(config['output'].keys())
assert len(keys)==10,keys
cal_fresh=np.load(p+'calibration_samples.npz')['x'].astype(np.float32)
reference=SmallRFResNet().eval()
reference.load_state_dict(st)
maxima=np.zeros(10)
with torch.no_grad():
 for row in cal_fresh:
  a=torch.from_numpy(row[None,:,None,:]); vals=[a]
  a=torch.relu(reference.head(a));vals.append(a)
  t=torch.relu(reference.res1.conv1(a));vals.append(t)
  t=reference.res1.conv2(t);vals.append(t)
  a=torch.relu(t+a);vals.append(a)
  t=torch.relu(reference.res2.conv1(a));vals.append(t)
  t=reference.res2.conv2(t);vals.append(t)
  a=torch.relu(t+a);vals.append(a)
  a=a.mean(dim=(2,3));vals.append(a)
  vals.append(reference.fc(a))
  for j,v in enumerate(vals):maxima[j]=max(maxima[j],float(v.abs().max()))
for key,m in zip(keys,maxima):
 old=config['output'][key]
 pos=max(-8,min(15,int(math.floor(math.log(127.0/max(m,1e-12),2)))))
 config['output'][key]=[8,pos]
 print('CALIB_SCALE',key,'maximum',m,'old',old,'new',[8,pos],flush=True)
with open(config_path,'w') as f:json.dump(config,f,indent=2)

print('CALIB_SECONDS',time.monotonic()-t,flush=True)
model=SmallRFResNet().eval()
model.load_state_dict(st)
quant=torch_quantizer('test',model,(inp,),output_dir=out,device=torch.device('cpu'))
qm=quant.quant_model
with torch.no_grad():
 pred=np.concatenate([qm(torch.from_numpy(row[None,:,None,:])).numpy() for row in x],axis=0)
 gold=np.load(p+'heldout220.npz')['y']
 print('QUANT_METRICS samples={} fp32_top1_match={} quant_accuracy={} fp32_accuracy={} max_abs={}'.format(
 len(x),float(np.mean(pred.argmax(axis=1)==ref['y'].argmax(axis=1))),
 float(np.mean(pred.argmax(axis=1)==gold)),float(np.mean(ref['y'].argmax(axis=1)==gold)),
 float(np.max(np.abs(pred-ref['y'])))),flush=True)
 np.savez(out+'/heldout220_predictions.npz',pred=pred,fp32=ref['y'],gold=gold)
 qm(inp)
quant.export_xmodel(output_dir=out,deploy_check=False)
print('EXPORT_SECONDS',time.monotonic()-t,flush=True)
