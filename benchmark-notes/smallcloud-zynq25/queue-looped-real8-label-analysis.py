from pathlib import Path
import json,time,os
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
out=root/'hls4ml_looped_real8_csim_20261211'
record=root/'looped_real8_labeled_analysis_20261211.json'
def save(r):
 tmp=record.with_suffix('.tmp');tmp.write_text(json.dumps(r,indent=2)+'\n');os.replace(tmp,record)
def live():
 try:
  p=Path('/proc/33074')
  return p.joinpath('stat').read_text().split()[2]!='Z' and b'timed_stage.py' in p.joinpath('cmdline').read_bytes()
 except FileNotFoundError:return False
save({'state':'waiting','scope':'8 exploratory real images, valid labels, host C simulation only'})
while live():time.sleep(15)
try:
 r=json.loads((out/'result.json').read_text())
 if r.get('status')!='completed':
  save({'state':'not_started','reason':'C simulation failed, interrupted or missing','csim_status':r});raise SystemExit(1)
 d=np.load(root/'cloudsen_real_batch_32.npz')
 fp=d['fp32'].argmax(1); labels=d['label'];mask=d['valid'].astype(bool)
 hls=np.loadtxt(out/'tb_data/csim_results.log').reshape(8,4,32,32).argmax(1)
 def metrics(pred):
  y=labels[mask].astype(int);z=pred[mask].astype(int)
  matrix=np.zeros((4,4),dtype=np.int64)
  for a,b in zip(y,z):matrix[a,b]+=1
  classes=[]
  for k in range(4):
   union=int(matrix[k,:].sum()+matrix[:,k].sum()-matrix[k,k])
   classes.append(None if not union else float(matrix[k,k]/union))
  return {'correct':int((y==z).sum()),'valid_pixels':int(len(y)),'pixel_accuracy':float(np.mean(y==z)),'mean_iou_present_classes':float(np.mean([x for x in classes if x is not None])),'per_class_iou':classes,'confusion_rows_label_cols_prediction':matrix.tolist()}
 result={'state':'completed','scope':'8 exploratory CloudSEN12-derived ROIs; approximate preprocessing, training overlap unknown; host C simulation only','baseline_exact':r['baseline_exact'],'pixel_agreement':float(np.mean(fp==hls)),'fp32':metrics(fp),'hls':metrics(hls)}
 save(result);print(json.dumps(result))
except Exception as e:
 save({'state':'failed','error':repr(e)});raise
