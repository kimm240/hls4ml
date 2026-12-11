from pathlib import Path
import hashlib,json,time,traceback,datetime
import numpy as np
from PIL import Image
base=Path('/home/user/ai-toolchain-benchmark-20261208');p=base/'resnet50_comparison/vitis_ai_realcal32_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'Prepare 32 held-out and 32 disjoint calibration COCO128 inputs for Vitis AI ResNet50 host fake-quant comparison','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':['COCO128 training images; no ImageNet labels','direct resize 224x224 not ImageNet validation crop','calibration dataset and evaluation dataset are disjoint images but both COCO128'],'cases':[]}
t=time.monotonic()
try:
 files=sorted((base/'datasets/coco128/images/train2017').glob('*.jpg'));assert len(files)>=64
 prior=json.loads((base/'resnet50_comparison/finn/realcal_coco32_consistency_20261211/result.json').read_text());assert prior['state']=='completed'
 mean=np.array([.485,.456,.406],dtype=np.float32)[None,:,None,None];std=np.array([.229,.224,.225],dtype=np.float32)[None,:,None,None]
 xs=[]
 for i,f in enumerate(files[:64]):
  img=Image.open(f).convert('RGB').resize((224,224),Image.Resampling.BILINEAR)
  x=((np.asarray(img,dtype=np.float32).transpose(2,0,1)[None]/255.0-mean)/std).astype(np.float32)
  sha=hashlib.sha256(x.tobytes()).hexdigest()
  if i<32:assert sha==prior['cases'][i]['input_sha256'] and f.name==prior['cases'][i]['name']
  d['cases'].append({'name':f.name,'split':'evaluation' if i<32 else 'calibration','input_sha256':sha,'file_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'fp32_top1':prior['cases'][i]['fp32_top1'] if i<32 else None})
  xs.append(x)
 assert len(set(c['file_sha256'] for c in d['cases']))==64
 np.savez_compressed(p/'inputs.npz',x=np.concatenate(xs))
 d['inputs_npz_sha256']=hashlib.sha256((p/'inputs.npz').read_bytes()).hexdigest();d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(p/'inputs.json').write_text(json.dumps(d,indent=2)+'\n')
