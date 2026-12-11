from pathlib import Path
import json, hashlib, datetime
base=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
out=base/'matched_four_path_summary_20261211'
out.mkdir(exist_ok=True)
sources={
 'vitis':base/'vitis_ai_realcal32_20261211/result.json',
 'finn':base/'finn/quant8_coco32cal_rewrite_eval32_20261211/result.json',
 'brevitas':base/'finn/quant8_coco32cal_20261211/result.json',
 'hls4ml':base/'hls4ml_coco4_fixed32_csim_20261211/result.json',
}
d={k:json.loads(p.read_text()) for k,p in sources.items()}
assert all(d[k]['state']=='completed' for k in ['vitis','finn','brevitas'])
v=d['vitis']['evaluation']; f=d['finn']['cases']; b=d['brevitas']['evaluation']
assert len(v)==len(f)==len(b)==32
assert [(x['name'],x['input_sha256']) for x in d['vitis']['calibration']] == [(x['name'],x['input_sha256']) for x in d['brevitas']['calibration']]
h={x['input_sha256']:x for x in d['hls4ml']['cases'] if x['status']=='completed'}
rows=[]
for a,c,z in zip(v,f,b):
 assert a['name']==c['name']==z['name'] and a['input_sha256']==c['input_sha256']==z['input_sha256']
 assert a['fp32_top1']==c['fp32_top1']==z['fp32_torch_top1']
 r={'name':a['name'],'input_sha256':a['input_sha256'],'fp32':a['fp32_top1'],'vitis_host_fakequant':a['fakequant_top1'],'brevitas_host_fakequant':c['brevitas_top1'],'finn_rewritten_qonnx':c['rewritten_top1']}
 if r['input_sha256'] in h:
  x=h[r['input_sha256']]
  assert x['name']==r['name'] and x['fp32_top1']==r['fp32']
  r['hls4ml_fixed32_csim']=x['hls_top1']
  r['hls4ml_max_abs_error_vs_fp32']=x['max_abs_error']
 rows.append(r)
keys=['vitis_host_fakequant','brevitas_host_fakequant','finn_rewritten_qonnx','hls4ml_fixed32_csim']
summary={k:{'n':sum(k in r for r in rows),'top1_equals_fp32':sum(r[k]==r['fp32'] for r in rows if k in r)} for k in keys}
summary['vitis_equals_finn']={'n':32,'count':sum(r['vitis_host_fakequant']==r['finn_rewritten_qonnx'] for r in rows)}
result={'state':'completed','scope':'Same weights and input hashes; same calibration images for FINN and Vitis; host numeric checks, not FPGA benchmark','source_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in sources.items()},'limitations':['COCO images have no ImageNet labels; top-1 agreement is not accuracy','Vitis and Brevitas use different quantization algorithms even when calibration image set is shared','Vitis values are CPU fake quant, FINN values are QONNX CPU execution','hls4ml values are CPU C simulation with modified 32-bit typedefs, not FPGA latency','Different source process workloads and time windows; no speed or FPGA resource comparison','hls4ml cases are an incremental snapshot'], 'hls4ml_source_state':d['hls4ml']['state'],'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'summary':summary,'rows':rows}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(summary,indent=2))
