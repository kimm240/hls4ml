import ctypes, hashlib, json, time
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
base=p.parent
x=np.load(base.parent/"heldout220.npz")["x"].astype(np.float32)[:,:,None,:].transpose(0,2,3,1).copy()
old=np.load(base/"hls4ml_resource_rf_fix_csim_outputs.npy").reshape(220,11)
ref=np.load(base/"onnx_outputs.npy").reshape(220,11)
lib=ctypes.CDLL(str(p/"firmware/rf_square-3676ae3f.so"))
f=lib.rf_square_float
ptr=ctypes.POINTER(ctypes.c_float);f.argtypes=[ptr,ptr];f.restype=None
out=np.empty((220,11),dtype=np.float32)
t=time.monotonic()
for i in range(220):
 f(x[i].ctypes.data_as(ptr),out[i].ctypes.data_as(ptr))
r={"scope":"host C++ simulation only; serial-loop HLS pragma does not alter C semantics; FPGA RTL not validated",
   "samples":220,"scores":out.size,"exact_match_original_scores":int(np.count_nonzero(out==old)),
   "max_abs_error_original":float(np.max(np.abs(out-old))),"top1_matches_onnx":int((out.argmax(1)==ref.argmax(1)).sum()),
   "max_abs_error_onnx":float(np.max(np.abs(out-ref))),"elapsed_seconds":time.monotonic()-t,
   "candidate_header_sha256":hashlib.sha256((p/"firmware/nnet_utils/nnet_activation.h").read_bytes()).hexdigest()}
np.save(p/"outputs.npy",out)
(p/"result.json").write_text(json.dumps(r,indent=2)+"\n")
print(json.dumps(r,indent=2))
if r["exact_match_original_scores"]!=2420 or r["top1_matches_onnx"]!=220:raise SystemExit(1)
