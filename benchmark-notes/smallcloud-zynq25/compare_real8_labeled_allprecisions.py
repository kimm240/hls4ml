from pathlib import Path
import hashlib,json,numpy as np
p=Path(__file__).resolve().parent
datafile=p/'cloudsen_real_batch_32.npz'
d=np.load(datafile)
y=d['label'];valid=d['valid'];fp=d['fp32']
assert y.shape==valid.shape==(8,32,32) and fp.shape==(8,4,32,32)
h16=np.loadtxt(p/'hls4ml_looped_real8_csim_20261211/tb_data/csim_results.log').reshape(8,4,32,32)
h24=np.loadtxt(p/'hls4ml_real_batch_fixed24_6_csim_20261210/tb_data/csim_results.log').reshape(8,4,32,32)
finn=d['finn_quant_synthetic']
assert finn.shape==fp.shape
results={}
for name,logits in [('FP32 CPU',fp),('hls4ml fixed16 Csim',h16),('hls4ml partial fixed24 Csim',h24),('FINN fake quant CPU',finn)]:
 pred=logits.argmax(1);gt=y[valid];pr=pred[valid]
 mat=np.bincount(gt*4+pr,minlength=16).reshape(4,4)
 union=mat.sum(1)+mat.sum(0)-np.diag(mat)
 iou=[float(mat[i,i]/union[i]) if union[i] else None for i in range(4)]
 results[name]={'valid_pixels':int(valid.sum()),'correct':int((pr==gt).sum()),
                'pixel_accuracy':float((pr==gt).mean()),
                'pixel_agreement_vs_fp32':float((pred[valid]==fp.argmax(1)[valid]).mean()),
                'mean_iou_present_classes':float(np.mean([v for v in iou if v is not None])),
                'class_iou':iou,'confusion_label_by_prediction':mat.tolist(),
                'per_image_pixel_accuracy':[float((pred[i][valid[i]]==y[i][valid[i]]).mean()) for i in range(8)]}
out={'state':'completed','scope':'same 8 exploratory CloudSEN12-derived 32x32 ROIs and SmallCloudNet; all execution CPU or host C simulation',
     'caveats':['approximate preprocessing; model-training overlap unknown; 8 patches are not representative',
                'HLS partial fixed24 is manual typedef widening, not uniformly 24-bit or proof of hardware',
                'FINN fake-quant graph calibrated on synthetic data; no FINN RTL or FPGA run',
                'pixel accuracy affected by class imbalance: 6407/8192 pixels are class 0',
                'IoU averages only classes with nonzero union'],
     'data_sha256':hashlib.sha256(datafile.read_bytes()).hexdigest(),'results':results}
(p/'real8_allprecisions_labeled_20261211.json').write_text(json.dumps(out,indent=2)+chr(10))
print(json.dumps(out,indent=2))
