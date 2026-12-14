from pathlib import Path
import hashlib,json,numpy as np
p=Path(__file__).resolve().parent;base=p.parent;src=base/'ort_reference_one.npz';out=base/'live_same_input_scalar_recheck_20261214/scalar_outputs.npz'
with np.load(src) as z:x=np.asarray(z['input'],dtype=np.float32).reshape(1,-1).copy()
with np.load(out) as z:ys=[np.asarray(z['head%d'%i],dtype=np.float32).reshape(-1).copy() for i in range(3)]
y=np.concatenate(ys).reshape(1,-1)
assert x.shape==(1,1228800) and y.shape==(1,2142000) and np.isfinite(x).all() and np.isfinite(y).all()
def sha(q):
 h=hashlib.sha256()
 with q.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
d=p/'tb_data';d.mkdir(exist_ok=True)
for name,a in [('tb_input_features.dat',x),('tb_output_predictions.dat',y)]:
 q=d/name
 if q.exists():raise RuntimeError('refusing overwrite '+str(q))
 np.savetxt(q,a,fmt='%.9g');assert np.array_equal(np.loadtxt(q,dtype=np.float32).reshape(a.shape),a)
r={'scope':'one real image, host scalar-candidate raw-head reference, fixture only; not RTL, accuracy or FPGA','samples':1,'input_values':int(x.size),'head_sizes':[int(z.size) for z in ys],'input_archive_sha256':sha(src),'host_output_archive_sha256':sha(out),'input_text_sha256':sha(d/'tb_input_features.dat'),'expected_text_sha256':sha(d/'tb_output_predictions.dat'),'float32_roundtrip_exact':True}
(p/'fixture_identity.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
