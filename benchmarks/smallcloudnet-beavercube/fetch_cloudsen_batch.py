from pathlib import Path
import json,time,traceback
import numpy as np
import tacoreader,rasterio
p=Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube');t=time.monotonic();r={'scope':'exploratory four validation and four test CloudSEN12+ ROIs; original model training overlap unknown','status':'started','samples':[]}
try:
 ds=tacoreader.load('tacofoundation:cloudsen12-l1c');used=set();images=[];labels=[]
 for split in ('validation','test'):
  subset=np.flatnonzero(((ds['tortilla:data_split'].astype(str).str.lower()==split)&(ds['label_type'].astype(str).str.lower()=='high')).to_numpy());n=0
  for i in subset:
   row=ds.iloc[int(i)];roi=str(row['roi_id'])
   if roi in used:continue
   s=ds.read(int(i))
   with rasterio.open(s.read(0)) as src:img=src.read([4,3,2])
   with rasterio.open(s.read(1)) as src:label=src.read(1)
   if img.shape!=(3,512,512) or label.shape!=(512,512):continue
   images.append(img);labels.append(label);used.add(roi);r['samples'].append({'split':split,'roi_id':roi,'sample_id':str(row['tortilla:id'])});print('read',split,roi,flush=True);n+=1
   if n==4:break
  if n!=4:raise ValueError(f'only {n} samples for {split}')
 np.savez_compressed(p/'cloudsen_real_batch_raw.npz',rgb=np.stack(images),label=np.stack(labels));r['status']='downloaded'
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
r['elapsed_seconds']=time.monotonic()-t;(p/'cloudsen_real_batch_manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2),flush=True)
