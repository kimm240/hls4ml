from pathlib import Path
import json,hashlib,collections,datetime
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
src={'w8a8':root/'quant8_coco32cal_20261211/result.json','w4a8':root/'quant4w8a_coco32cal_20261211/result.json','w4a4':root/'quant4_coco32cal_20261211/result.json','mixed_w8ends_w4internal_a8':root/'quant4mixed_coco32cal_20261211/result.json','w4perchannel_a8':root/'quant4pcw8a_coco32cal_20261211/result.json'}
src['mixed_perchannel']=root/'quant4mixedpc_coco32cal_20261211/result.json'
data={k:json.loads(p.read_text()) for k,p in src.items()}
assert all(v['state']=='completed' for v in data.values())
assert len({v['checkpoint_sha256'] for v in data.values()})==1
ref=data['w8a8']
for d in data.values():
 assert [(x['name'],x['input_sha256']) for x in d['calibration']]==[(x['name'],x['input_sha256']) for x in ref['calibration']]
 assert [(x['name'],x['input_sha256'],x['fp32_torch_top1']) for x in d['evaluation']]==[(x['name'],x['input_sha256'],x['fp32_torch_top1']) for x in ref['evaluation']]
rows=[]
for j in range(len(ref['evaluation'])):
 a=ref['evaluation'][j];r={'name':a['name'],'input_sha256':a['input_sha256'],'fp32_top1':a['fp32_torch_top1']}
 for k in src:r[k+'_top1']=data[k]['evaluation'][j]['brevitas_top1']
 rows.append(r)
summary={}
for k in src:
 d=data[k];counts=collections.Counter(x['brevitas_top1'] for x in d['evaluation'])
 summary[k]={'samples':len(rows),'top1_equal_fp32':sum(r[k+'_top1']==r['fp32_top1'] for r in rows),'distinct_predicted_classes':len(counts),'most_common_predictions':counts.most_common(5),'max_abs_error_vs_fp32':d['summary']['max_abs_error'],'qonnx_sha256':d['qonnx_sha256'],'total_record_wall_seconds':d['wall_seconds']}
out={'state':'completed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Same 32 calibration and 32 held-out images, same FP32 weights, CPU Brevitas fake quant','source_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in src.items()},'checkpoint_sha256':ref['checkpoint_sha256'],'summary':summary,'rows':rows,'limits':['32 COCO images not labeled as ImageNet, agreement is not accuracy','CPU fake quant, no FINN hardware or FPGA','naive post-training schemes without retraining, not general 4-bit capability','shared host durations not controlled performance comparisons']}
p=root/'quant_precision_compare_six_20261211';p.mkdir(exist_ok=True);(p/'result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(summary,indent=2))
