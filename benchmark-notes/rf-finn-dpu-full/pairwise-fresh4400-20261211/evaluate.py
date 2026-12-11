import json, sys, time, numpy as np, torch
from torch import nn
from pytorch_nndct.apis import torch_quantizer
from nndct_shared.utils import set_option_value
set_option_value('nndct_equalization',False)
set_option_value('nndct_param_corr',False)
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
mode=sys.argv[1]
dirs={'default':'individual_predictions_fresh4400_20261211/default_quant','maxrange':'individual_predictions_fresh4400_20261211/maxrange_quant'}
assert mode in dirs
model=SmallRFResNet().eval()
weights=np.load(p+'legacy13_rf_original_weights.npz')
st=model.state_dict()
for name in st:
 a=weights[name]
 if a.ndim==3:a=a[:,:,None,:]
 st[name]=torch.from_numpy(a.copy())
model.load_state_dict(st)
d=np.load(p+'legacy13_fresh4400.npz');x=d['x'];y=d['y'];fp=d['fp32']
q=torch_quantizer('test',model,(torch.from_numpy(x[:1,:,None,:].copy()),),output_dir=p+'vitis_ai/'+dirs[mode],device=torch.device('cpu')).quant_model
t=time.monotonic()
with torch.no_grad():
 pred=np.concatenate([q(torch.from_numpy(row[None,:,None,:].copy())).numpy() for row in x],axis=0)
seconds=time.monotonic()-t
per=[]
for snr in sorted(set(d['snr'])):
 mask=d['snr']==snr
 per.append({'snr_db':int(snr),'samples':int(mask.sum()),'fp32_correct':int(np.sum(fp[mask].argmax(1)==y[mask])),'quant_correct':int(np.sum(pred[mask].argmax(1)==y[mask])),'agreement':int(np.sum(pred[mask].argmax(1)==fp[mask].argmax(1)))})
result={'samples':len(x),'mode':mode,'fp32_correct':int(np.sum(fp.argmax(1)==y)),'quant_correct':int(np.sum(pred.argmax(1)==y)),'agreement':int(np.sum(pred.argmax(1)==fp.argmax(1))),'max_abs_error':float(np.max(np.abs(pred-fp))),'per_snr':per,'quant_host_loop_seconds':seconds}
np.savez_compressed(p+'vitis_ai/individual_predictions_fresh4400_20261211/'+mode+'_predictions.npz',pred=pred,y=y,snr=d['snr'])
out=p+'vitis_ai/individual_predictions_fresh4400_20261211/'+mode+'_result.json'
with open(out,'w') as f:json.dump(result,f,indent=2)
print('FRESH_METRICS',json.dumps(result),flush=True)
