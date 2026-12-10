from pathlib import Path
import codecs,json,pickle,time
import numpy as np
class SafeUnpickler(pickle.Unpickler):
 def find_class(self,m,n):
  if m in ('numpy.core.multiarray','numpy._core.multiarray') and n in ('_reconstruct','scalar'):return getattr(np.core.multiarray,n)
  if m=='numpy' and n in ('ndarray','dtype'):return getattr(np,n)
  if m=='_codecs' and n=='encode':return codecs.encode
  raise pickle.UnpicklingError(f'blocked pickle global {m}.{n}')
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf');out=root/'calibration_multi_20261210';out.mkdir(exist_ok=False)
r={'status':'running','scope':'deterministic additional training-only RadioML calibration signals, not test inputs'};(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');t=time.monotonic()
try:
 with (root/'RML2016.10a_dict.pkl').open('rb') as f:data=SafeUnpickler(f,encoding='latin1').load()
 rng=np.random.RandomState(42);old=np.load(root/'calibration_samples.npz')['x'];rows=[]
 for j,key in enumerate(sorted(data)):
  idx=rng.permutation(len(data[key]))[:100]
  if not np.array_equal(data[key][idx[0]],old[j]):raise ValueError(f'baseline calibration mismatch at {j}')
  rows.append(np.asarray(data[key][idx[:20]],dtype=np.float32))
 arr=np.stack(rows);assert arr.shape==(220,20,2,128)
 np.savez_compressed(out/'calibration_5.npz',x=arr[:,:5].reshape(-1,2,128))
 np.savez_compressed(out/'calibration_20.npz',x=arr.reshape(-1,2,128))
 r.update(status='completed',strata=len(rows),baseline_calibration_samples=220,calibration_5_samples=1100,calibration_20_samples=4400,selection='per-stratum seeded training indices 0..4 and 0..19; test uses index 80',wall_seconds=time.monotonic()-t)
except Exception as e:r.update(status='failed',error=repr(e),wall_seconds=time.monotonic()-t)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
