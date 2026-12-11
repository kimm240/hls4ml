from pathlib import Path
import json,time,hashlib,numpy as np
p=Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
out=p/'same4_segmentation_comparison_20261211';out.mkdir(exist_ok=True);t=time.monotonic()
datafile=p/'cloudsen_real_batch_32.npz';d=np.load(datafile)
labels=d['label'][4:];valid=d['valid'][4:].astype(bool);fp=d['fp32'][4:]
vfile=p/'vitis_ai/syntheticcal_test_outputs.npz';vai=np.load(vfile)['output']
paths={'hls_default':p/'hls4ml_real_batch_csim_20261210/tb_data/csim_results.log','hls_wide':p/'hls4ml_real_batch_fixed24_6_csim_20261210/tb_data/csim_results.log'}
arrays={'fp32':fp,'vitis_ai_fakequant_syntheticcal':vai}
for k,f in paths.items():arrays[k]=np.loadtxt(f).reshape(8,4,32,32)[4:]
assert labels.shape==valid.shape==(4,32,32)
assert all(v.shape==(4,4,32,32) and np.isfinite(v).all() for v in arrays.values())
baseline=fp.argmax(1);res={}
for name,a in arrays.items():
 pred=a.argmax(1)
 confusion=np.zeros((4,4),dtype=np.int64)
 np.add.at(confusion,(labels[valid],pred[valid]),1)
 iou=[]
 for c in range(4):
  tp=int(confusion[c,c]);union=int(confusion[c,:].sum()+confusion[:,c].sum()-tp)
  iou.append(tp/union if union else None)
 included=[v for v in iou if v is not None]
 res[name]={'pixel_agreement_vs_fp32_all':float((pred==baseline).mean()),'label_accuracy_valid':float((pred[valid]==labels[valid]).mean()),'valid_pixels':int(valid.sum()),'mean_iou_present_union':sum(included)/len(included),'class_iou':iou,'confusion_label_rows_prediction_cols':confusion.tolist(),'per_image_agreement_vs_fp32':[float((x==y).mean()) for x,y in zip(pred,baseline)]}
assert np.isclose(res['vitis_ai_fakequant_syntheticcal']['per_image_agreement_vs_fp32'],[.6923828125,.9599609375,.8046875,.78125]).all()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
r={'state':'completed','scope':'same four exploratory 32x32 CloudSEN12+ test ROIs, FP32 vs two hls4ml C-simulation precisions and Vitis AI CPU test mode','images':4,'data_sha256':sha(datafile),'vitis_ai_output_sha256':sha(vfile),'hls_result_sha256':{k:sha(f) for k,f in paths.items()},'results':res,'limitations':['HLS native C simulation, Vitis AI CPU fake-quant; no RTL, board, latency or resource comparison','only four ROIs and 32x32 preprocessing; original model train/test overlap unknown','Vitis AI used synthetic calibration; different quantization and precision across paths','IoU excludes classes with zero label-prediction union, and estimates are not population metrics'],'analysis_seconds':time.monotonic()-t}
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
lines=['# SmallCloudNet same-four-image segmentation comparison','','Four exploratory 32x32 CloudSEN12+ test ROIs. hls4ml uses C simulation; Vitis AI uses CPU fake quantization with synthetic calibration. Different precisions and calibration apply.','', '| Path | FP32 pixel agreement | Label accuracy (valid pixels) | Mean IoU, classes with nonzero union |','|---|---:|---:|---:|']
for name,x in res.items():lines.append('| %s | %.4f | %.4f | %.4f |'%(name,x['pixel_agreement_vs_fp32_all'],x['label_accuracy_valid'],x['mean_iou_present_union']))
lines+=['','Only four ROIs, approximate preprocessing and unknown original model training overlap; these numbers are descriptive, not representative accuracy. No RTL or FPGA latency is measured. See result.json for class IoU, confusion matrices and source hashes.']
(out/'README.md').write_text('\n'.join(lines)+'\n')
