from pathlib import Path
import json,os,time,traceback,hashlib,datetime,shutil
import numpy as np
import torch
from torchvision.models import resnet50
from pytorch_nndct.apis import torch_quantizer
base=Path('/work/resnet50_comparison');p=base/'vitis_ai_synthcal_eval32_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'Evaluate original one-synthetic-input-calibrated Vitis AI ResNet50 fake quantization on same 32 real images','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':[],'limits':['CPU PyTorch fake quantization, not compiled DPU model execution','32 COCO train images without ImageNet ground truth; agreement is not accuracy','same checkpoint and 32 evaluation images as 32-real-image calibration; calibration methods and inputs differ','original synthetic calibration and bias correction files copied, not altered','container 4 GiB/2 CPUs on shared host']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(str(q),str(p/'result.json'))
t0=time.monotonic();save()
try:
 real=base/'vitis_ai_realcal32_20261211';meta=json.loads((real/'inputs.json').read_text());refdata=json.loads((real/'result.json').read_text());x=np.load(real/'inputs.npz')['x'];assert meta['state']==refdata['state']=='completed' and x.shape==(64,3,224,224)
 old=base/'vitis_ai';quant=p/'quant';quant.mkdir(exist_ok=True)
 for name in ['quant_info.json','bias_corr.pth']:
  shutil.copy2(old/name,quant/name);d[name+'_sha256']=hashlib.sha256((quant/name).read_bytes()).hexdigest()
 torch.set_num_threads(1);weight=Path('/checkpoints/resnet50-11ad3fa6.pth');d['weights_sha256']=hashlib.sha256(weight.read_bytes()).hexdigest()
 model=resnet50(pretrained=False).eval();model.load_state_dict(torch.load(str(weight),map_location='cpu'))
 d['state']='setup';save();t=time.monotonic()
 q=torch_quantizer('test',model,(torch.from_numpy(x[0:1]),),output_dir=str(quant),device=torch.device('cpu'));qm=q.quant_model;d['setup_seconds']=time.monotonic()-t
 fixture=np.load(base/'input_and_reference.npz')['x'];assert fixture.shape==(1,3,224,224)
 with torch.no_grad():
  t=time.monotonic();smoke=qm(torch.from_numpy(fixture)).cpu().numpy()
  d['smoke']={'top1':int(smoke.argmax()),'expected_previous_top1':21,'seconds':time.monotonic()-t}
  if int(smoke.argmax())!=21:raise RuntimeError('Original synthetic calibration smoke top1 not reproduced')
  for i in range(32):
   info=meta['cases'][i];actual=hashlib.sha256(x[i:i+1].tobytes()).hexdigest();assert actual==info['input_sha256']==refdata['evaluation'][i]['input_sha256']
   d.update(state='evaluating',current=info['name']);save();t=time.monotonic();y=qm(torch.from_numpy(x[i:i+1])).cpu().numpy();sec=time.monotonic()-t
   assert y.size==1000 and np.isfinite(y).all()
   qtop=int(y.argmax());fp=int(refdata['evaluation'][i]['fp32_top1']);rtop=int(refdata['evaluation'][i]['fakequant_top1'])
   d['cases'].append({'name':info['name'],'input_sha256':actual,'fp32_top1':fp,'synthetic_calibration_top1':qtop,'real_calibration_top1':rtop,'synthetic_eq_fp32':qtop==fp,'real_eq_fp32':rtop==fp,'synthetic_eq_real':qtop==rtop,'seconds':sec});save()
 d['summary']={'count':len(d['cases']),'synthetic_eq_fp32':sum(c['synthetic_eq_fp32'] for c in d['cases']),'real_eq_fp32':sum(c['real_eq_fp32'] for c in d['cases']),'synthetic_eq_real':sum(c['synthetic_eq_real'] for c in d['cases'])};d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
