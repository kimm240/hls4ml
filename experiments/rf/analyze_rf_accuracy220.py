from pathlib import Path
import codecs,hashlib,json,pickle,time
import numpy as np
import onnxruntime as ort
class SafeUnpickler(pickle.Unpickler):
 def find_class(self,m,n):
  if m in ('numpy.core.multiarray','numpy._core.multiarray') and n in ('_reconstruct','scalar'):return getattr(np.core.multiarray,n)
  if m=='numpy' and n in ('ndarray','dtype'):return getattr(np,n)
  if m=='_codecs' and n=='encode':return codecs.encode
  raise pickle.UnpicklingError(f'blocked pickle global {m}.{n}')
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf');out=root/'matched_integer_accuracy220_20261210';out.mkdir(exist_ok=False)
r={'status':'running','scope':'220 stratified RadioML2016.10a test signals, one per modulation/SNR stratum; FP32 CPU and quantized model outputs; no board execution'};(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');t=time.monotonic()
try:
 held=np.load(root/'heldout220.npz');quant=np.loadtxt(root/'direct_integer8_finn_matched_20261210/native_220_outputs.txt',dtype=np.int64).reshape(220,11)
 meta=json.loads((root/'finn/rf_integer8_accuracy.json').read_text());classes=json.loads((root/'training.json').read_text())['classes']
 with (root/'RML2016.10a_dict.pkl').open('rb') as f:data=SafeUnpickler(f,encoding='latin1').load()
 keys=sorted(data);rng=np.random.RandomState(42)
 if len(keys)!=220:raise ValueError('expected 220 strata')
 for i,key in enumerate(keys):
  perm=rng.permutation(len(data[key]))[:100]
  if not np.array_equal(data[key][perm[80]],held['x'][i]) or classes[held['y'][i]]!=key[0]:raise ValueError(f'fixture or class mismatch at {i}')
  if perm[80] in perm[:80] or perm[80] in perm[:1]:raise ValueError('train/calibration overlap')
 del data
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
 session=ort.InferenceSession(str(root/'small_rf_resnet.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
 gold=np.concatenate([session.run(None,{'iq':x[None]})[0] for x in held['x']],axis=0)
 gold_delta=np.max(np.abs(gold-held['gold']))
 if gold_delta>1e-5:raise ValueError(f'FP32 ONNX output mismatch: {gold_delta}')
 y=held['y'];fp=gold.argmax(axis=1);qp=quant.argmax(axis=1);scale=meta['fc_output_scale']
 logit_err=np.abs(quant.astype(np.float64)*scale-gold)
 if int(np.count_nonzero(qp==y))!=meta['correct'] or int(np.count_nonzero(qp==fp))!=meta['float_agree']:raise ValueError('existing quant accuracy counts do not match')
 per_class=[]
 for i,name in enumerate(classes):
  mask=y==i;per_class.append({'name':name,'samples':int(mask.sum()),'fp32_correct':int(np.count_nonzero(fp[mask]==y[mask])),'int_correct':int(np.count_nonzero(qp[mask]==y[mask])),'agree':int(np.count_nonzero(fp[mask]==qp[mask]))})
 per_snr=[]
 snrs=np.array([k[1] for k in keys])
 for snr in sorted(set(snrs)):
  mask=snrs==snr;per_snr.append({'snr_db':int(snr),'samples':int(mask.sum()),'fp32_correct':int(np.count_nonzero(fp[mask]==y[mask])),'int_correct':int(np.count_nonzero(qp[mask]==y[mask])),'agree':int(np.count_nonzero(fp[mask]==qp[mask]))})
 r.update(status='completed',samples=220,fp32_correct=int(np.count_nonzero(fp==y)),int_correct=int(np.count_nonzero(qp==y)),top1_agree=int(np.count_nonzero(qp==fp)),fp32_recompute_max_abs_error=float(gold_delta),mean_abs_logit_error=float(logit_err.mean()),max_abs_logit_error=float(logit_err.max()),float_logit_scale=scale,per_class=per_class,per_snr=per_snr,selection='one deterministic test member per modulation/SNR stratum, index 80 of seeded 100; calibration is index 0; training indices 0..79',caveat='test set was evaluated every training epoch; this is not an untouched final evaluation; one example per stratum',model_sha256=hashlib.sha256((root/'finn/rf_integer8_full.onnx').read_bytes()).hexdigest(),wall_seconds=time.monotonic()-t)
except Exception as e:r.update(status='failed',error=repr(e),wall_seconds=time.monotonic()-t)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
