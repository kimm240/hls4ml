import json,time
from pathlib import Path
import numpy as np,torch
from torch import nn
from pytorch_nndct.apis import torch_quantizer
class Residual(nn.Module):
 def __init__(self):
  super().__init__();self.conv1=nn.Conv1d(8,8,3,padding=1);self.conv2=nn.Conv1d(8,8,3,padding=1)
 def forward(self,x):return torch.relu(self.conv2(torch.relu(self.conv1(x)))+x)
class SmallRFResNet(nn.Module):
 def __init__(self):
  super().__init__();self.head=nn.Conv1d(2,8,3,padding=1);self.res1=Residual();self.res2=Residual();self.fc=nn.Linear(8,11)
 def forward(self,x):
  x=torch.relu(self.head(x));x=self.res1(x);x=self.res2(x);return self.fc(x.mean(dim=2))
root=Path('/work/rf');out=root/'vitis_ai/recheck_accuracy220_20261210';out.mkdir(exist_ok=True);res=out/'result.json'
r={'status':'running','scope':'same 220 RadioML dataset signals; Vitis AI NNDCT fake-quant CPU simulation, not DPU execution','samples':220};res.write_text(json.dumps(r,indent=2)+'\n');t=time.monotonic()
try:
 torch.set_num_threads(1);m=SmallRFResNet().eval();m.load_state_dict(torch.load(str(root/'small_rf_resnet.pt'),map_location='cpu'))
 z=np.load(root/'heldout220.npz');x=z['x'];gold=z['gold'];y=z['y'];q=torch_quantizer('test',m,(torch.from_numpy(x[:1]),),output_dir=str(out/'quantize'),device=torch.device('cpu'))
 got=[]
 with torch.no_grad():
  for i in range(len(x)):got.append(q.quant_model(torch.from_numpy(x[i:i+1])).numpy().ravel())
 got=np.asarray(got);ints=np.loadtxt(root/'direct_integer8_finn_matched_20261210/native_220_outputs.txt',dtype=np.int64).reshape(220,11)
 fp=gold.argmax(1);vp=got.argmax(1);ip=ints.argmax(1)
 classes=json.loads((root/'training.json').read_text())['classes'];per_class=[]
 for j,name in enumerate(classes):
  mask=y==j;per_class.append({'name':name,'samples':int(mask.sum()),'fp32_correct':int((fp[mask]==y[mask]).sum()),'finn_integer_correct':int((ip[mask]==y[mask]).sum()),'vitis_fake_quant_correct':int((vp[mask]==y[mask]).sum()),'vitis_finn_agree':int((vp[mask]==ip[mask]).sum())})
 np.savez_compressed(out/'outputs.npz',vitis_fake_quant_logits=got,fp32_logits=gold,labels=y,finn_integer_logits=ints)
 r.update(status='completed',fp32_correct=int((fp==y).sum()),finn_integer_correct=int((ip==y).sum()),vitis_fake_quant_correct=int((vp==y).sum()),vitis_fp32_agreement=int((vp==fp).sum()),finn_fp32_agreement=int((ip==fp).sum()),vitis_finn_agreement=int((vp==ip).sum()),vitis_max_abs_logit_error=float(np.max(np.abs(got-gold))),vitis_mean_abs_logit_error=float(np.mean(np.abs(got-gold))),per_class=per_class,wall_seconds=time.monotonic()-t)
except Exception as e:r.update(status='failed',error=repr(e),wall_seconds=time.monotonic()-t)
res.write_text(json.dumps(r,indent=2)+'\n')
