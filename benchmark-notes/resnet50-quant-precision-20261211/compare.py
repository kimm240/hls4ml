from pathlib import Path
import json,hashlib,collections,datetime
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
src={'w8a8':root/'quant8_coco32cal_20261211/result.json','w4a8':root/'quant4w8a_coco32cal_20261211/result.json','w4a4':root/'quant4_coco32cal_20261211/result.json'}
data={k:json.loads(p.read_text()) for k,p in src.items()}
assert all(v['state']=='completed' for v in data.values())
assert len({v['checkpoint_sha256'] for v in data.values()})==1
ref=data['w8a8']
for label,d in data.items():
 assert [(x['name'],x['input_sha256']) for x in d['calibration']]==[(x['name'],x['input_sha256']) for x in ref['calibration']]
 assert [(x['name'],x['input_sha256'],x['fp32_torch_top1']) for x in d['evaluation']]==[(x['name'],x['input_sha256'],x['fp32_torch_top1']) for x in ref['evaluation']]
rows=[]
for entries in zip(*(data[k]['evaluation'] for k in src)):
 a,b,c=entries
 rows.append({'name':a['name'],'input_sha256':a['input_sha256'],'fp32_top1':a['fp32_torch_top1'],'w8a8_top1':a['brevitas_top1'],'w4a8_top1':b['brevitas_top1'],'w4a4_top1':c['brevitas_top1']})
summ={}
for k in src:
 d=data[k];counts=collections.Counter(x['brevitas_top1'] for x in d['evaluation'])
 summ[k]={'samples':len(rows),'top1_equal_fp32':sum(r[k+'_top1']==r['fp32_top1'] for r in rows),'distinct_predicted_classes':len(counts),'most_common_predictions':counts.most_common(5),'max_abs_error_vs_fp32':d['summary']['max_abs_error'],'qonnx_sha256':d['qonnx_sha256'],'total_record_wall_seconds':d['wall_seconds']}
result={'state':'completed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Same 32 calibration and 32 held-out inputs, same pretrained checkpoint, Brevitas CPU fake quant','source_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in src.items()},'checkpoint_sha256':ref['checkpoint_sha256'],'summary':summ,'rows':rows,'limits':['COCO128 images do not carry ImageNet classification labels; agreement is not accuracy','CPU fake quant, not compiled FINN hardware, RTL or FPGA','W4 variants are naive post-training quantization, not trained or optimized','real graph conversion may change scores, compare separately','W4A4 first attempt evaluated but failed export and its startup memory guard had a shell quoting error; retry completed under corrected guards','different shared-host load, wall times are not controlled performance comparison']}
p=root/'quant_precision_compare_20261211';p.mkdir(exist_ok=True);(p/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(summ,indent=2))
