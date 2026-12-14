import numpy as np,hashlib,json
from pathlib import Path
base=Path("/home/user/ai-toolchain-benchmark-20261208")
p=Path(__file__).parent
x=np.load(base/"rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].copy()
y=np.load(base/"engines/allo-rf-squarepool-20261212/outputs.npz")["fp32"].astype(np.float32).copy()
old=json.loads((base/"engines/allo-rf-squarepool-20261212/result.json").read_text())
assert x.shape==(220,2,1,128) and y.shape==(220,11)
assert hashlib.sha256(x.tobytes()).hexdigest()==old["input_sha256"]
assert hashlib.sha256(y.tobytes()).hexdigest()==old["fp32_output_sha256"]
(p/"input.bin").write_bytes(x.tobytes());(p/"expected.bin").write_bytes(y.tobytes())
print("REFERENCE_HASHES_PASS",old["input_sha256"],old["fp32_output_sha256"])
