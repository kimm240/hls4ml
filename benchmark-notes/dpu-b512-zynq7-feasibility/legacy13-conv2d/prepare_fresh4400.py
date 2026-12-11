import codecs,hashlib,json,pickle
import numpy as np, onnxruntime as ort
from pathlib import Path
class SafeUnpickler(pickle.Unpickler):
 def find_class(self,m,n):
  if m in ('numpy.core.multiarray','numpy._core.multiarray') and n in ('_reconstruct','scalar'):return getattr(np.core.multiarray,n)
  if m=='numpy' and n in ('ndarray','dtype'):return getattr(np,n)
  if m=='_codecs' and n=='encode':return codecs.encode
  raise pickle.UnpicklingError('blocked pickle global '+m+'.'+n)
p=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
with (p/'RML2016.10a_dict.pkl').open('rb') as f:data=SafeUnpickler(f,encoding='latin1').load()
classes=json.loads((p/'training.json').read_text())['classes']
rng=np.random.RandomState(42);rows=[];labels=[];snrs=[];prior=set()
def digest(row):return hashlib.sha256(row.tobytes()).digest()
for key,arr in sorted(data.items()):
 perm=rng.permutation(len(arr))
 for row in arr[perm[:100]]:prior.add(digest(row))
 rows.append(np.asarray(arr[perm[100:120]],dtype=np.float32))
 labels.extend([classes.index(key[0])]*20);snrs.extend([key[1]]*20)
x=np.concatenate(rows);y=np.array(labels);snrs=np.array(snrs)
assert len(x)==4400 and len(prior)==22000
assert not (prior & {digest(row) for row in x})
opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
session=ort.InferenceSession(str(p/'small_rf_resnet.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
logits=np.concatenate([session.run(None,{'iq':row[None]})[0] for row in x])
dest=p/'legacy13_fresh4400.npz'
assert not dest.exists()
np.savez_compressed(dest,x=x,y=y,snr=snrs,fp32=logits)
print('FRESH_SET',len(x),'classes',len(classes),'first100_overlap',0,'fp32_correct',int(np.sum(logits.argmax(1)==y)))
