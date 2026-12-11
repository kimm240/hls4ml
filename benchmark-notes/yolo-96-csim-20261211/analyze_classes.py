from pathlib import Path
import json,hashlib,time,yaml
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'yolo/yolov5n_raw_heads_hls4ml_20261211/lut8192_same96_eval'
orig=json.loads((p/'result_96_audited.json').read_text())
again=json.loads((p/'result_96_class_recheck.json').read_text())
assert orig['state']==again['state']=='completed' and again['hls_cache_hits']==96 and again['processed_hls']==96
assert again['evaluation_images']==orig['evaluation_images'] and again['library_sha256']==orig['library_sha256']
for mode in ['fp32_onnx','hls_csim']:
 for metric in ['precision','recall','map50','map50_95']:
  assert abs(orig[mode][metric]-again[mode][metric])<1e-12,(mode,metric)
names=yaml.safe_load((root/'upstream/yolov5/data/coco128.yaml').read_text())['names']
a=again['fp32_onnx']['per_class_map50_95'];b=again['hls_csim']['per_class_map50_95'];counts=again['class_counts']
assert a.keys()==b.keys()==counts.keys()
rows=[]
for key in a:
 i=int(key);rows.append({'class_id':i,'name':names[i],'labels':counts[key],'fp32_map50_95':a[key],'hls_map50_95':b[key],'difference_hls_minus_fp32':b[key]-a[key]})
rows.sort(key=lambda x:abs(x['difference_hls_minus_fp32']),reverse=True)
d={'state':'completed','scope':'Cached-output per-class AP@0.5:0.95 comparison on 96 COCO128 training-subset images','source_sha256':hashlib.sha256((p/'result_96_class_recheck.json').read_bytes()).hexdigest(),'same_images_and_library':True,'aggregate_metrics_exactly_reproduced':True,'hls_cache_hits':96,'classes_with_labels':len(rows),'rows':rows,'limitations':['small training subset, not held-out accuracy','class AP can be unstable when few labels','HLS C simulation on CPU and CPU decode/NMS, not FPGA performance','per-class AP is not per-class AP50']}
(p/'class_comparison.json').write_text(json.dumps(d,indent=2)+'\n')
