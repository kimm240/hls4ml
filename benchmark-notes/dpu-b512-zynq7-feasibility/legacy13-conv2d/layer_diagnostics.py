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
out=p+'vitis_ai/legacy13_conv2d_layer_diagnostics_v3_20261211';os.makedirs(out,exist_ok=True)
t=time.monotonic()
quant=torch_quantizer('calib',model,(inp,),output_dir=out,device=torch.device('cpu'))
with torch.no_grad():
 for row in cal:quant.quant_model(torch.from_numpy(row[None,:,None,:]))
quant.export_quant_config()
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
 # Align named tensors in the original model and generated model; equalization
 # and bias correction are disabled to keep their intermediate scales comparable.
 import json, math
 x=ref['x'].astype(np.float32)
 ref_model=SmallRFResNet().eval()
 ref_model.load_state_dict(st)
 positions={0:12,2:8,4:8,5:7,7:6,9:5,10:2,12:4,13:4,14:6}
 stats={k:{'n':0,'sum_sq':0.0,'max_abs_error':0.0,'float_max_abs':0.0,'quant_max_abs':0.0,'saturated':0} for k in positions}
 with torch.no_grad():
  for row in x:
   tx=torch.from_numpy(row[None,:,None,:])
   qm(tx.clone())
   a=tx; vals={0:a}
   a=torch.relu(ref_model.head(a));vals[2]=a
   t=torch.relu(ref_model.res1.conv1(a));vals[4]=t
   t=ref_model.res1.conv2(t);vals[5]=t
   a=torch.relu(t+a);vals[7]=a
   t=torch.relu(ref_model.res2.conv1(a));vals[9]=t
   t=ref_model.res2.conv2(t);vals[10]=t
   a=torch.relu(t+a);vals[12]=a
   a=a.mean(dim=(2,3));vals[13]=a
   vals[14]=ref_model.fc(a)
   for k,pos in positions.items():
    v=vals[k].detach().numpy().astype(np.float64)
    q=getattr(qm,'output_module_'+str(k)).detach().numpy().astype(np.float64)
    assert v.shape==q.shape,(k,v.shape,q.shape)
    err=q-v; d=stats[k];d['n']+=v.size;d['sum_sq']+=float((err*err).sum())
    d['max_abs_error']=max(d['max_abs_error'],float(np.max(np.abs(err))))
    d['float_max_abs']=max(d['float_max_abs'],float(np.max(np.abs(v))))
    d['quant_max_abs']=max(d['quant_max_abs'],float(np.max(np.abs(q))))
    lo=-128.0/(2**pos);hi=127.0/(2**pos)
    d['saturated']+=int(np.count_nonzero((q<=lo)|(q>=hi)))
 for k,d in stats.items():
  d['rmse']=math.sqrt(d.pop('sum_sq')/d['n']);d['saturation_fraction']=d['saturated']/d['n']
 print('LAYER_DIAGNOSTICS',json.dumps(stats,sort_keys=True),flush=True)
 with open(out+'/layer_diagnostics.json','w') as f:json.dump(stats,f,indent=2)

 qm(inp)
quant.export_xmodel(output_dir=out,deploy_check=False)
print('EXPORT_SECONDS',time.monotonic()-t,flush=True)
