from pathlib import Path
import json,datetime,collections
base=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
p=base/'vitis_ai_realcal32_20261211'
v=json.loads((p/'result.json').read_text());f=json.loads((base/'finn/realcal_coco32_consistency_20261211/result.json').read_text())
assert v['state']=='completed' and f['state']=='completed'
rows=[]
for a,b in zip(v['evaluation'],f['cases']):
 assert a['name']==b['name'] and a['input_sha256']==b['input_sha256'] and a['fp32_top1']==b['fp32_top1']
 rows.append({'name':a['name'],'input_sha256':a['input_sha256'],'fp32_top1':a['fp32_top1'],'vitis_fakequant_top1':a['fakequant_top1'],'finn_qonnx_top1':b['rewritten_top1'],'vitis_equals_fp32':a['same_top1'],'finn_equals_fp32':b['rewritten_vs_fp32_top1'],'vitis_equals_finn':a['fakequant_top1']==b['rewritten_top1']})
d={'state':'completed','scope':'Matched 32-image CPU prediction comparison across FP32, Vitis AI host fake-quant and rewritten FINN QONNX','limitations':['top-1 agreement is not accuracy; COCO128 labels not ImageNet classification labels','Vitis uses 32 distinct real-image calibration examples; FINN uses augmentations of one bus image, different quantization','Vitis values are CPU fake-quant, not DPU xmodel execution','FINN QONNX uses rewritten graph, not generated HLS/RTL','no FPGA latency or resource comparison'],'rows':rows,'summary':{'total':len(rows),'vitis_eq_fp32':sum(r['vitis_equals_fp32'] for r in rows),'finn_eq_fp32':sum(r['finn_equals_fp32'] for r in rows),'vitis_eq_finn':sum(r['vitis_equals_finn'] for r in rows),'all_three_equal':sum(r['vitis_equals_fp32'] and r['finn_equals_fp32'] for r in rows)},'finish_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(p/'matched_finn_summary.json').write_text(json.dumps(d,indent=2)+'\n')
