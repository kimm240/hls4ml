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
method=sys.argv[1]
if method not in ('max','mean','median'):raise ValueError('unsupported calibration statistic')
root=Path('/work/rf');out=root/'vitis_ai'/('tune_stats_'+method+'_20261210');out.mkdir(exist_ok=False)
status=out/'result.json';r={'status':'running','scope':'exploratory Vitis AI quantizer calibration and CPU fake-quant evaluation; not DPU execution','calib_statistic_method':method,'samples':220};status.write_text(json.dumps(r,indent=2)+'\n');t=time.monotonic()
try:
 torch.set_num_threads(1);m=SmallRFResNet().eval();m.load_state_dict(torch.load(str(root/'small_rf_resnet.pt'),map_location='cpu'))
 cal=np.load(root/'calibration_samples.npz')['x'];d=np.load(root/'heldout220.npz');x=d['x'];y=d['y'];gold=d['gold'];assert cal.shape[0]==220 and x.shape[0]==220
 config={'target_device':'DPU','tensor_quantize_config':{'activation':{'calib_statistic_method':method},'input':{'calib_statistic_method':method}}}
 cp=out/'quant_config.json';cp.write_text(json.dumps(config,indent=2)+'\n')
 qpath=out/'quant';inp=torch.from_numpy(cal[:1]);quant=torch_quantizer('calib',m,(inp,),output_dir=str(qpath),device=torch.device('cpu'),quant_config_file=str(cp))
 with torch.no_grad():
  for z in cal:quant.quant_model(torch.from_numpy(z[None]))
 quant.export_quant_config();r['calibration_seconds']=time.monotonic()-t;status.write_text(json.dumps(r,indent=2)+'\n')
 qtest=torch_quantizer('test',m,(inp,),output_dir=str(qpath),device=torch.device('cpu'),quant_config_file=str(cp))
 logits=[]
 with torch.no_grad():
  for z in x:logits.append(qtest.quant_model(torch.from_numpy(z[None])).numpy().ravel())
 logits=np.asarray(logits);fp=gold.argmax(1);pred=logits.argmax(1)
 np.savez_compressed(out/'outputs.npz',logits=logits,labels=y,fp32_logits=gold)
 r.update(status='fake_quant_completed',correct=int((pred==y).sum()),fp32_correct=int((fp==y).sum()),agree_fp32=int((pred==fp).sum()),max_abs_logit_error=float(np.max(np.abs(logits-gold))),mean_abs_logit_error=float(np.mean(np.abs(logits-gold))),wall_seconds=time.monotonic()-t)
 status.write_text(json.dumps(r,indent=2)+'\n')
 try:
  qtest.export_xmodel(output_dir=str(qpath),deploy_check=False)
  paths=list(qpath.glob('*.xmodel'));r.update(xmodel_export='completed' if paths else 'missing',xmodel_paths=[str(p) for p in paths])
 except Exception as e:r.update(xmodel_export='failed',xmodel_error=repr(e))
except (Exception,SystemExit) as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc(),wall_seconds=time.monotonic()-t)
status.write_text(json.dumps(r,indent=2)+'\n')
