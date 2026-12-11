from pathlib import Path
import hashlib,json,struct,time,numpy as np
p=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
out=p/'snr_comparison_fresh4400_20261211';out.mkdir(exist_ok=True)
t=time.monotonic()
datafile=p/'legacy13_fresh4400.npz'; board=p/'zynq7_finn_fresh4400_20261211'
data=np.load(datafile);labels=data['y'];snr=data['snr'];fp=data['fp32'].argmax(1)
run=json.loads((board/'board_run.json').read_text()); assert run['state']=='completed' and run['matched_outputs']==48400
q=json.loads((board/'qonnx_all4400_result.json').read_text());assert q['state']=='completed' and q['matched_outputs']==48400
arr=[]
for batch in run['batches']:
 name='batch_%04d_%03d.output.bin'%(batch['offset'],batch['count'])
 raw=(board/name).read_bytes();assert len(raw)==batch['count']*60
 arr.extend(struct.iter_unpack('<15i',raw))
assert len(arr)==len(labels)==len(snr)==4400
board_pred=np.array(arr,dtype=np.int64)[:,:11].argmax(1)
defaults=json.loads((p/'vitis_ai/fresh4400_default_20261211.json').read_text())
maxrange=json.loads((p/'vitis_ai/fresh4400_maxrange_20261211.json').read_text())
assert defaults['samples']==maxrange['samples']==4400
by_default={r['snr_db']:r for r in defaults['per_snr']}
by_max={r['snr_db']:r for r in maxrange['per_snr']}
assert len(by_default)==len(by_max)==20
rows=[]
for sn in sorted(set(snr)):
 mask=snr==sn;n=int(mask.sum()); f=int(np.sum(fp[mask]==labels[mask])); b=int(np.sum(board_pred[mask]==labels[mask]))
 a=by_default[int(sn)];c=by_max[int(sn)]
 assert a['samples']==c['samples']==n and a['fp32_correct']==c['fp32_correct']==f
 rows.append({'snr_db':int(sn),'samples':n,'fp32_correct':f,'finn_board_correct':b,'vai_default_fakequant_cpu_correct':a['quant_correct'],'vai_maxrange_fakequant_cpu_correct':c['quant_correct']})
assert sum(r['finn_board_correct'] for r in rows)==1260
result={'state':'completed','scope':'Descriptive per-SNR accuracy on identical 4400 RadioML2016a examples; FINN on physical board and Vitis AI 1.3 quantizer test mode on CPU','data_sha256':hashlib.sha256(datafile.read_bytes()).hexdigest(),'samples':4400,'rows':rows,'totals':{k:sum(r[k] for r in rows) for k in ('fp32_correct','finn_board_correct','vai_default_fakequant_cpu_correct','vai_maxrange_fakequant_cpu_correct')},'limitations':['Vitis AI quantizer test mode CPU simulation, not DPU execution','Vitis AI uses equivalent Conv2D network with distinct quantization; FINN uses separately quantized integer graph','examples from the same corpus as training and not a generalization guarantee','no FPGA speed or resource comparison follows','aggregate reports cross-checked for SNR sample count and FP32 counts; individual Vitis predictions were not retained'],'aggregation_wall_seconds':time.monotonic()-t}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
lines=['# RF model comparison by signal-to-noise ratio','','Same 4,400 RadioML2016a samples. FINN is physical-board integer inference; Vitis AI columns are quantizer test-mode CPU results using an equivalent Conv2D model and different quantization. Not DPU execution.','', '| SNR dB | N | FP32 correct | FINN board correct | Vitis AI default correct | Vitis AI max-range correct |','|---:|---:|---:|---:|---:|---:|']
for r in rows:lines.append('| {snr_db} | {samples} | {fp32_correct} | {finn_board_correct} | {vai_default_fakequant_cpu_correct} | {vai_maxrange_fakequant_cpu_correct} |'.format(**r))
z=result['totals'];lines.append('| Total | 4400 | {fp32_correct} | {finn_board_correct} | {vai_default_fakequant_cpu_correct} | {vai_maxrange_fakequant_cpu_correct} |'.format(**z))
lines+=['','Each SNR has 220 examples; data are from the same corpus as the training set. The Vitis AI per-SNR reports were produced separately; their individual predictions were not saved, so pairwise agreement with FINN cannot be computed here. See result.json for data hash and constraints.']
(out/'README.md').write_text('\n'.join(lines)+'\n')
