from pathlib import Path
import json,datetime,hashlib
base=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
v=json.loads((base/'vitis_ai_realcal32_20261211/result.json').read_text())
b=json.loads((base/'finn/quant8_coco32cal_20261211/result.json').read_text())
assert v['state']=='completed' and b['state']=='completed' and len(v['calibration'])==len(b['calibration'])==32 and len(v['evaluation'])==len(b['evaluation'])==32
for a,c in zip(v['calibration'],b['calibration']):assert a['name']==c['name'] and a['input_sha256']==c['input_sha256']
rows=[]
for a,c in zip(v['evaluation'],b['evaluation']):
 assert a['name']==c['name'] and a['input_sha256']==c['input_sha256'] and a['fp32_top1']==c['fp32_torch_top1'] and c['fp32_engines_agree']
 rows.append({'name':a['name'],'input_sha256':a['input_sha256'],'fp32_top1':a['fp32_top1'],'vitis_fakequant_top1':a['fakequant_top1'],'brevitas_fakequant_top1':c['brevitas_top1'],'vitis_eq_fp32':a['same_top1'],'brevitas_eq_fp32':c['same_top1'],'vitis_eq_brevitas':a['fakequant_top1']==c['brevitas_top1']})
d={'state':'completed','scope':'Same model weights, same 32 calibration and same 32 held-out inputs: Vitis AI vs Brevitas CPU quantization','limitations':['quantization algorithms, precision representation and calibration methods differ','COCO training images, no ImageNet labels; prediction agreement is not accuracy','FP32 baseline is host PyTorch, no board or FPGA latency','Brevitas graph exported but this comparison does not execute QONNX or synthesized FINN','Vitis compiled xmodel not executed on DPU'],'summary':{'total':len(rows),'vitis_eq_fp32':sum(r['vitis_eq_fp32'] for r in rows),'brevitas_eq_fp32':sum(r['brevitas_eq_fp32'] for r in rows),'vitis_eq_brevitas':sum(r['vitis_eq_brevitas'] for r in rows),'all_three_equal':sum(r['vitis_eq_fp32'] and r['brevitas_eq_fp32'] for r in rows)},'vitis_calibration_wall_s':sum(a['seconds'] for a in v['calibration']),'brevitas_calibration_wall_s':b['calibration_seconds'],'vitis_total_wall_s':v['wall_seconds'],'brevitas_total_wall_s':b['wall_seconds'],'rows':rows,'finish_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
p=base/'finn/quant8_coco32cal_20261211';(p/'matched_vitis_summary.json').write_text(json.dumps(d,indent=2)+'\n')
