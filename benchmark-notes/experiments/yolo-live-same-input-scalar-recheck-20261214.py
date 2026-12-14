#!/usr/bin/env python3
from pathlib import Path
import ctypes,hashlib,json,os,subprocess,sys,time,traceback
import numpy as np

p=Path(__file__).resolve().parent
base=p.parent
ref=base/"ort_reference_one.npz"
projects={"original":base/"verified_hls_graph_cap64_lut8192_stream",
          "scalar":base/"cap64_lut8192_scalar_zcu104_20261211"}
def sha(path):
 h=hashlib.sha256()
 with path.open("rb") as f:
  for block in iter(lambda:f.read(1048576),b""):h.update(block)
 return h.hexdigest()
def save(name,data):
 tmp=p/(name+".tmp");tmp.write_text(json.dumps(data,indent=2)+"\n");os.replace(tmp,p/name)
if len(sys.argv)>1:
 name=sys.argv[1];libpaths=list((projects[name]/"firmware").glob("myproject-*.so"))
 if len(libpaths)!=1:raise SystemExit("expected one library")
 with np.load(ref) as f:x=np.ascontiguousarray(f["input"],dtype=np.float32)
 with np.load(base/"cap64_lut8192_outputs_one.npz") as f:
  outputs=[np.zeros(f["head%d"%i].shape,dtype=np.float32) for i in range(3)]
 library=ctypes.CDLL(str(libpaths[0]));fun=library.myproject_float
 ptr=ctypes.POINTER(ctypes.c_float);fun.argtypes=[ptr,ptr,ptr,ptr];fun.restype=None
 start=time.monotonic();fun(x.ctypes.data_as(ptr),*[a.ctypes.data_as(ptr) for a in outputs]);elapsed=time.monotonic()-start
 np.savez(p/(name+"_outputs.npz"),**{"head%d"%i:a for i,a in enumerate(outputs)})
 save(name+"_metadata.json",{"input_sha256":hashlib.sha256(x.tobytes()).hexdigest(),
       "reference_archive_sha256":sha(ref),"library_sha256":sha(libpaths[0]),"inference_host_seconds":elapsed})
 raise SystemExit(0)
record={"state":"running","scope":"one real image, live original-buffer and scalar-buffer full YOLO raw-head host C++ simulation in separate processes; no RTL, FPGA or held-out accuracy"}
save("result.json",record)
try:
 for name in ("original","scalar"):
  record["stage"]=name;save("result.json",record)
  with (p/(name+".log")).open("w") as log:
   subprocess.run([sys.executable,str(p/"run.py"),name],check=True,stdout=log,stderr=subprocess.STDOUT)
 a=json.loads((p/"original_metadata.json").read_text());b=json.loads((p/"scalar_metadata.json").read_text())
 if a["input_sha256"]!=b["input_sha256"] or a["reference_archive_sha256"]!=b["reference_archive_sha256"]:
  raise ValueError("input or archive hash differs")
 heads=[]
 with np.load(p/"original_outputs.npz") as left, np.load(p/"scalar_outputs.npz") as right:
  for i in range(3):
   x,y=left["head%d"%i],right["head%d"%i]
   if x.shape!=y.shape or not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError("shape/nonfinite")
   diff=np.abs(x-y);heads.append({"head":i,"values":int(x.size),"exact_values":int((x==y).sum()),"max_abs":float(diff.max())})
 ok=all(h["values"]==h["exact_values"] for h in heads)
 record.update(state="passed" if ok else "mismatch",heads=heads,input_sha256=a["input_sha256"],original=a,scalar=b)
except Exception as e:record.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save("result.json",record)
raise SystemExit(0 if record["state"]=="passed" else 1)
