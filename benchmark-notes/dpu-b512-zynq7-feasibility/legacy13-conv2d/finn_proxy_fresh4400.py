from pathlib import Path
import json,subprocess,time,numpy as np
p=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
native=p/'direct_integer8_finn_matched_20261210/native_batch'
old=p/'direct_integer8_finn_matched_20261210/native_220_inputs.txt'
prior=np.loadtxt(p/'direct_integer8_finn_matched_20261210/native_220_outputs.txt',dtype=np.int64)
with old.open('r') as f:r=subprocess.run([str(native)],stdin=f,stdout=subprocess.PIPE,check=True)
again=np.fromstring(r.stdout.decode(),sep=' ',dtype=np.int64).reshape(-1,11)
assert np.array_equal(again,prior)
d=np.load(p/'legacy13_fresh4400.npz');x=d['x'];scale=json.loads((p/'finn/rf_integer8_accuracy.json').read_text())['input_scale']
q=np.clip(np.rint(x[:,:,None,:]/scale),-128,127).astype(np.int8).reshape(len(x),-1)
input_path=p/'fresh4400_finn_integer_inputs.txt'
np.savetxt(input_path,q,fmt='%d')
t=time.monotonic()
with input_path.open('r') as f:r=subprocess.run([str(native)],stdin=f,stdout=subprocess.PIPE,check=True)
wall=time.monotonic()-t
out=np.fromstring(r.stdout.decode(),sep=' ',dtype=np.int64).reshape(-1,11);assert out.shape==(4400,11)
fp=d['fp32'];y=d['y']
result={'samples':len(x),'integer_correct':int(np.sum(out.argmax(1)==y)),'fp32_correct':int(np.sum(fp.argmax(1)==y)),'agreement':int(np.sum(out.argmax(1)==fp.argmax(1))),'native_batch_wall_seconds':wall,'prior220_exact':True,'scope':'native C++ integer proxy for prior verified FINN-equivalent model; not FPGA or QONNX execution on these inputs'}
(p/'vitis_ai/fresh4400_finn_proxy_20261211.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
