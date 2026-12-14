from pathlib import Path
import hashlib,json,numpy as np
p=Path(__file__).resolve().parent
source=p.parent.parent/'heldout220.npz'
x=np.load(source)['x'].astype(np.float32)[:,:,None,:].transpose(0,2,3,1).copy().reshape(220,256)
y=np.load(p/'outputs.npy').astype(np.float32).reshape(220,11)
assert np.isfinite(x).all() and np.isfinite(y).all()
d=p/'tb_data'; d.mkdir(exist_ok=True)
for name,a in [('tb_input_features.dat',x),('tb_output_predictions.dat',y)]:
 out=d/name
 if out.exists(): raise RuntimeError(f'refusing overwrite {out}')
 np.savetxt(out,a,fmt='%.9g')
 assert np.array_equal(np.loadtxt(out,dtype=np.float32),a)
r={'scope':'fixture only; reference outputs are host C++ serial candidate, not RTL or FPGA; compare ONNX separately','samples':220,'input_values_per_sample':256,'scores_per_sample':11,'source_archive_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_outputs_sha256':hashlib.sha256((p/'outputs.npy').read_bytes()).hexdigest(),'input_text_sha256':hashlib.sha256((d/'tb_input_features.dat').read_bytes()).hexdigest(),'expected_text_sha256':hashlib.sha256((d/'tb_output_predictions.dat').read_bytes()).hexdigest(),'float32_roundtrip_exact':True}
(p/'fixture_identity.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
