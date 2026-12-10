from pathlib import Path
import hashlib,json
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf');vai=root/'vitis_ai';out=vai/'calibration_comparison_20261210';out.mkdir(exist_ok=False)
d=np.load(root/'heldout220.npz');labels=d['y'];gold=d['gold'];fp=gold.argmax(1);fin=np.loadtxt(root/'direct_integer8_finn_matched_20261210/native_220_outputs.txt',dtype=np.int64).reshape(220,11).argmax(1)
if not np.array_equal(labels,np.repeat(np.arange(11),20)):raise ValueError('unexpected class/SNR ordering')
inputs=[('baseline220',vai/'recheck_accuracy220_20261210/outputs.npz','vitis_fake_quant_logits'),('calib1100',vai/'tune_calib5_20261210/outputs.npz','logits'),('calib4400',vai/'tune_calib20_20261210/outputs.npz','logits')]
classes=json.loads((root/'training.json').read_text())['classes'];res={'status':'running','scope':'same 220 RadioML dataset signals, exploratory calibration-size selection; Vitis fake-quant CPU, not DPU runtime','fp32_correct':int((fp==labels).sum()),'finn_integer_correct':int((fin==labels).sum()),'variants':[]}
for name,path,key in inputs:
 z=np.load(path);y=z['labels'];g=z['fp32_logits'];q=z[key]
 if not np.array_equal(y,labels) or not np.array_equal(g,gold) or q.shape!=(220,11):raise ValueError('input/FP32 alignment mismatch')
 pred=q.argmax(1);err=np.abs(q-gold)
 entry={'name':name,'correct':int((pred==y).sum()),'agree_fp32':int((pred==fp).sum()),'agree_finn':int((pred==fin).sum()),'max_abs_logit_error':float(err.max()),'mean_abs_logit_error':float(err.mean()),'per_class':[],'per_snr':[]}
 for i,cl in enumerate(classes):
  m=labels==i;entry['per_class'].append({'class':cl,'correct':int((pred[m]==y[m]).sum()),'samples':int(m.sum())})
 for i,snr in enumerate(range(-20,20,2)):
  mask=np.arange(220)%20==i;entry['per_snr'].append({'snr_db':snr,'correct':int((pred[mask]==y[mask]).sum()),'samples':int(mask.sum())})
 if name!='baseline220':
  n=5 if name=='calib1100' else 20;d=vai/('tune_calib%d_20261210'%n)
  info=json.loads((d/'result.json').read_text());part=json.loads((d/'partition_analysis.json').read_text())
  if info.get('status')!='fake_quant_completed' or int((d/'compile_zcu104_exit.txt').read_text())!=0:raise ValueError('variant did not compile')
  model=d/'compiled_zcu104'/('rf_calib%d.xmodel'%n)
  entry.update(calibration_samples=info['calibration_samples'],calibration_seconds=info['calibration_seconds'],xmodel_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),devices=part['devices'])
 else:entry['calibration_samples']=220
 res['variants'].append(entry)
res['status']='completed';res['caveats']='model test split was evaluated each epoch; selecting a calibration configuration using these labels makes this exploratory, not a final held-out accuracy; hardware runtime not measured'
(out/'result.json').write_text(json.dumps(res,indent=2)+'\n')
