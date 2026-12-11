from pathlib import Path
import json,numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
d=np.load(root/'cloudsen_real_batch_32.npz');mask=d['valid'][4:].astype(bool);labels=d['label'][4:]
models={'FP32':d['fp32'][4:],
 'hls_fixed16':np.loadtxt(root/'hls4ml_real_batch_csim_20261210/tb_data/csim_results.log').reshape(8,4,32,32)[4:],
 'hls_partial_fixed24':np.loadtxt(root/'hls4ml_real_batch_fixed24_6_csim_20261210/tb_data/csim_results.log').reshape(8,4,32,32)[4:],
 'VitisAI_fakequant_realcal':np.load(root/'vitis_ai_realcal/test_fakequant_outputs.npz')['output'],
 'FINN_fakequant_syntheticcal':d['finn_quant_synthetic'][4:],
 'FINN_fakequant_realcal':np.load(root/'finn_quant8_realcal/test_fakequant_outputs.npz')['output'],
 'VitisAI_fakequant_syntheticcal':np.load(root/'vitis_ai/syntheticcal_test_outputs.npz')['output']}
assert all(v.shape==(4,4,32,32) for v in models.values())
fp=models['FP32'].argmax(1)
def evaluate(v):
 pred=v.argmax(1); y=labels[mask].astype(int);z=pred[mask].astype(int); matrix=np.zeros((4,4),dtype=np.int64)
 for a,b in zip(y,z):matrix[a,b]+=1
 ious=[]
 for k in range(4):
  union=int(matrix[k,:].sum()+matrix[:,k].sum()-matrix[k,k])
  ious.append(None if not union else float(matrix[k,k]/union))
 return {'pixels':len(y),'correct':int(np.sum(y==z)),'pixel_accuracy':float(np.mean(y==z)),
 'fp32_agreement':float(np.mean(pred==fp)),'iou':ious,'mean_iou_present_classes':float(np.mean([a for a in ious if a is not None])),
 'confusion_rows_label_cols_prediction':matrix.tolist(),'max_abs_score_error':float(np.max(np.abs(v-models['FP32'])))}
r={'scope':'same four exploratory CloudSEN12-derived 32x32 patches (indices 4..7), approximate preprocessing and training overlap unknown, CPU quantizer or host HLS C simulation only; not hardware',
 'calibration':'Real-calibrated models used first 4 validation patches; synthetic-calibrated models used synthetic inputs; HLS fixed point',
 'class_pixel_counts':[int(np.sum(labels[mask]==i)) for i in range(4)],
 'results':{k:evaluate(v) for k,v in models.items()}}
out=root/'real4_matched_path_comparison_v2_20261211.json';out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
