import os, time, numpy as np, torch
from torch import nn
from pytorch_nndct.apis import torch_quantizer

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
out=p+'vitis_ai/legacy13_conv2d_output_scale2_20261211';os.makedirs(out,exist_ok=True)
t=time.monotonic()
quant=torch_quantizer('calib',model,(inp,),output_dir=out,device=torch.device('cpu'))
with torch.no_grad():
 for row in cal:quant.quant_model(torch.from_numpy(row[None,:,None,:]))
quant.export_quant_config()
import json
config_path=out+'/quant_info.json'
with open(config_path) as f: config=json.load(f)
matches=[k for k in config['output'] if 'Linear[fc]' in k]
assert len(matches)==1,matches
print('OUTPUT_SCALE_ADJUST',matches[0],config['output'][matches[0]],'->',[8,2],flush=True)
config['output'][matches[0]]=[8,2]
with open(config_path,'w') as f: json.dump(config,f,indent=2)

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
