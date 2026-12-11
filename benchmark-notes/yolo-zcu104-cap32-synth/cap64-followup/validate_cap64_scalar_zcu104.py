from pathlib import Path
import ctypes,hashlib,json,os,time,traceback,numpy as np
p=Path(__file__).resolve().parent;proj=p/"cap64_lut8192_scalar_zcu104_20261211";out=p/"cap64_scalar_zcu104_validation.json";m=json.loads((proj/"manifest.json").read_text())
d={"state":"running","scope":"one real image; full YOLO raw heads, scalar-buffer versus previously saved original-buffer cap64 LUT8192 host HLS C sim; no RTL, FPGA, decode, NMS, or held-out accuracy"}
def save():
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
save()
try:
 assert all(hashlib.sha256((proj/n).read_bytes()).hexdigest()==h for n,h in m["source_files"].items())
 old=p/"cap64_lut8192_outputs_one.npz";assert hashlib.sha256(old.read_bytes()).hexdigest()==m["baseline_output_sha256"]
 assert hashlib.sha256((p/"ort_reference_one.npz").read_bytes()).hexdigest()==m["reference_archive_sha256_at_preflight"]
 ref=np.load(p/"ort_reference_one.npz");baseline=np.load(old);x=np.ascontiguousarray(ref["input"],dtype=np.float32)
 outputs=[np.zeros(baseline[f"head{i}"].shape,dtype=np.float32) for i in range(3)]
 libs=list((proj/"firmware").glob("myproject-*.so"));assert len(libs)==1
 fn=ctypes.CDLL(str(libs[0])).myproject_float;ptr=ctypes.POINTER(ctypes.c_float);fn.argtypes=[ptr,ptr,ptr,ptr];fn.restype=None
 t=time.monotonic();fn(x.ctypes.data_as(ptr),*[a.ctypes.data_as(ptr) for a in outputs]);d["csim_wall_seconds"]=time.monotonic()-t
 heads=[]
 for i,a in enumerate(outputs):
  b=baseline[f"head{i}"];delta=np.abs(a-b);heads.append({"head":i,"values":int(a.size),"exact_values":int(np.count_nonzero(a==b)),"max_abs":float(delta.max())})
 d.update(state="completed" if all(h["exact_values"]==h["values"] for h in heads) else "mismatch",heads=heads,input_sha256=hashlib.sha256(x.tobytes()).hexdigest(),library_sha256=hashlib.sha256(libs[0].read_bytes()).hexdigest(),baseline_output_sha256=m["baseline_output_sha256"])
except Exception as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save();print(json.dumps(d,indent=2));raise SystemExit(0 if d["state"]=="completed" else 1)
