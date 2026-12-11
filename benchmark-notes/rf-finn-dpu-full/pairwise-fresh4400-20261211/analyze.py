from pathlib import Path
import json,hashlib,time,struct,numpy as np
rf=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
p=rf/'vitis_ai/individual_predictions_fresh4400_20261211'; board=rf/'zynq7_finn_fresh4400_20261211';start=time.monotonic()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
data=np.load(rf/'legacy13_fresh4400.npz'); y=data['y']; snr=data['snr'];fp=data['fp32'].argmax(1)
expected=json.loads((board/'board_run.json').read_text()); assert expected['state']=='completed' and expected['matched_outputs']==48400
frames=[]
for batch in expected['batches']:
 raw=(board/('batch_%04d_%03d.output.bin'%(batch['offset'],batch['count']))).read_bytes()
 assert len(raw)==batch['count']*60
 frames.extend(struct.iter_unpack('<15i',raw))
assert len(frames)==4400
finn=np.asarray(frames,dtype=np.int64)[:,:11].argmax(1)
out={'state':'preparing','scope':'Per-example top-1 comparison for same 4400 RF inputs: FINN physical-board outputs vs Vitis AI 1.3 test-mode quantized CPU simulation','data_sha256':sha(rf/'legacy13_fresh4400.npz'),'samples':4400,'limitations':['Vitis AI predictions are CPU fake-quant test mode, not DPU execution','Vitis AI equivalent Conv2D model uses different quantization from FINN','same corpus as training; no generalization claim','comparisons are classification not exact score matches','host timing is not FPGA latency']}
for mode in ['default','maxrange']:
 z=np.load(p/(mode+'_predictions.npz')); assert np.array_equal(z['y'],y) and np.array_equal(z['snr'],snr)
 scores=z['pred'];assert scores.shape==(4400,11) and np.isfinite(scores).all()
 pred=scores.argmax(1)
 old=json.loads((rf/'vitis_ai'/('fresh4400_'+mode+'_20261211.json')).read_text())
 new=json.loads((p/(mode+'_result.json')).read_text())
 for key in ['samples','fp32_correct','quant_correct','agreement','max_abs_error','per_snr']:
  assert old[key]==new[key],(mode,key)
 assert int(np.sum(pred==y))==old['quant_correct'] and int(np.sum(pred==fp))==old['agreement']
 same=pred==finn; fgood=finn==y; vgood=pred==y
 per=[]
 for n in sorted(set(snr)):
  mask=snr==n
  per.append({'snr_db':int(n),'samples':int(mask.sum()),'prediction_agreement':int(np.sum(same&mask)),'finn_only_correct':int(np.sum(fgood&~vgood&mask)),'vai_only_correct':int(np.sum(~fgood&vgood&mask)),'both_correct':int(np.sum(fgood&vgood&mask)),'neither_correct':int(np.sum(~fgood&~vgood&mask))})
 mode_result={'prediction_sha256':sha(p/(mode+'_predictions.npz')),'prior_aggregate_exact':True,'prediction_agreement':int(same.sum()),'finn_only_correct':int(np.sum(fgood&~vgood)),'vai_only_correct':int(np.sum(~fgood&vgood)),'both_correct':int(np.sum(fgood&vgood)),'neither_correct':int(np.sum(~fgood&~vgood)),'per_snr':per}
 assert sum(mode_result[k] for k in ['finn_only_correct','vai_only_correct','both_correct','neither_correct'])==4400
 out[mode]=mode_result
out.update(state='completed',analysis_wall_seconds=time.monotonic()-start)
(p/'pairwise_result.json').write_text(json.dumps(out,indent=2)+'\n')
