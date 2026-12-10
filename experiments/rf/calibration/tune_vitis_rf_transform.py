import json,sys,time,traceback
from pathlib import Path
import numpy as np,torch
from torch import nn
from pytorch_nndct.apis import torch_quantizer
class Residual(nn.Module):
 def __init__(self):super().__init__();self.conv1=nn.Conv1d(8,8,3,padding=1);self.conv2=nn.Conv1d(8,8,3,padding=1)
 def forward(self,x):return torch.relu(self.conv2(torch.relu(self.conv1(x)))+x)
class SmallRFResNet(nn.Module):
 def __init__(self):super().__init__();self.head=nn.Conv1d(2,8,3,padding=1);self.res1=Residual();self.res2=Residual();self.fc=nn.Linear(8,11)
 def forward(self,x):x=torch.relu(self.head(x));x=self.res1(x);x=self.res2(x);return self.fc(x.mean(dim=2))
variants={'no_cle':(False,True),'no_bias_corr':(True,False),'neither':(False,False)};name=sys.argv[1]
if name not in variants:raise ValueError('unknown variant')
cle,corr=variants[name];root=Path('/work/rf');out=root/'vitis_ai'/('tune_transform_'+name+'_20261210');out.mkdir(exist_ok=False);res=out/'result.json';t=time.monotonic()
r={'status':'running','scope':'exploratory Vitis AI quantizer transform options, fake-quant CPU, not DPU execution','variant':name,'include_cle':cle,'include_bias_corr':corr,'calibration_samples':1100,'test_samples':220};res.write_text(json.dumps(r,indent=2)+'\n')
try:
 torch.set_num_threads(1);m=SmallRFResNet().eval();m.load_state_dict(torch.load(str(root/'small_rf_resnet.pt'),map_location='cpu'))
 cal=np.load(root/'calibration_multi_20261210/calibration_5.npz')['x'];d=np.load(root/'heldout220.npz');x=d['x'];y=d['y'];gold=d['gold'];assert len(cal)==1100 and len(x)==220
 cfg={'target_device':'DPU','include_cle':cle,'include_bias_corr':corr};cp=out/'quant_config.json';cp.write_text(json.dumps(cfg,indent=2)+'\n')
 qpath=out/'quant';inp=torch.from_numpy(cal[:1]);q=torch_quantizer('calib',m,(inp,),output_dir=str(qpath),device=torch.device('cpu'),quant_config_file=str(cp))
 with torch.no_grad():
  for row in cal:q.quant_model(torch.from_numpy(row[None]))
 q.export_quant_config();r.update(status='calibrated',calibration_seconds=time.monotonic()-t);res.write_text(json.dumps(r,indent=2)+'\n')
 q=torch_quantizer('test',m,(inp,),output_dir=str(qpath),device=torch.device('cpu'),quant_config_file=str(cp));got=[]
 with torch.no_grad():
  for row in x:got.append(q.quant_model(torch.from_numpy(row[None])).numpy().ravel())
 got=np.asarray(got);fp=gold.argmax(1);pred=got.argmax(1);np.savez_compressed(out/'outputs.npz',logits=got,labels=y,fp32_logits=gold)
 r.update(status='fake_quant_completed',correct=int((pred==y).sum()),fp32_correct=int((fp==y).sum()),agree_fp32=int((pred==fp).sum()),max_abs_logit_error=float(np.max(np.abs(got-gold))),mean_abs_logit_error=float(np.mean(np.abs(got-gold))),fake_quant_seconds=time.monotonic()-t);res.write_text(json.dumps(r,indent=2)+'\n')
 try:
  q.export_xmodel(output_dir=str(qpath),deploy_check=False);paths=list(qpath.glob('*.xmodel'));r.update(xmodel_export='completed' if paths else 'missing',xmodel_paths=[str(p) for p in paths])
 except Exception as e:r.update(xmodel_export='failed',xmodel_error=repr(e))
except (Exception,SystemExit) as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc(),wall_seconds=time.monotonic()-t)
res.write_text(json.dumps(r,indent=2)+'\n')
if r['status']!='fake_quant_completed':raise SystemExit(1)
