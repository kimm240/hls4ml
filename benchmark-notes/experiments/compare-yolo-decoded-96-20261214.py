#!/usr/bin/env python3
from pathlib import Path
import datetime,json,os,time,traceback
import numpy as np
p=Path(__file__).resolve().parent
base=p.parent
before=base/"lut8192_same96_eval"
original_sha="2ad074b44f1863c5f102be231574eb957378648aeac66ba3599990cc30648aec"
scalar_sha="6d8c585a9f25426e91a4315440ec32a26617aac9c3bbb35284522baeb3f58d84"
out=p/"decoded_comparison.json"
record={"state":"waiting","scope":"96 matching input-hash cached decoded predictions, original vs scalar host C++ / CPU ONNX decode; not RTL, hardware or independent accuracy"}
def save():
 tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(record,indent=2)+"\n");os.replace(tmp,out)
def alive(pid,needle):
 try:return needle.encode() in Path("/proc/%d/cmdline"%pid).read_bytes()
 except FileNotFoundError:return False
save()
while True:
 state=(p/"launcher_status.txt").read_text().strip()
 if state=="completed":break
 if state=="failed":
  record.update(state="not_completed",upstream=state);save();raise SystemExit(1)
 if not alive(394299,str(base/"launch_scalar96_20261214.sh")):
  record.update(state="launcher_missing",upstream=state);save();raise SystemExit(1)
 time.sleep(60)
try:
 result=json.loads((p/"result_96.json").read_text())
 prev=json.loads((before/"result_96_audited.json").read_text())
 if result["state"]!="completed" or result["processed_hls"]!=96 or result["library_sha256"]!=scalar_sha:raise ValueError("scalar result incomplete")
 if prev["state"]!="completed" or prev["processed_hls"]!=96 or prev["library_sha256"]!=original_sha:raise ValueError("baseline incomplete")
 if result["evaluation_images"]!=prev["evaluation_images"]:raise ValueError("selected filenames differ")
 files=sorted((p/"cache").glob("*_"+scalar_sha+".npz"))
 if len(files)!=96:raise ValueError("expected 96 unique scalar input caches, got %d"%len(files))
 rows=[]
 for f in files:
  input_sha=f.name.split("_")[0]
  other=before/"cache"/(input_sha+"_"+original_sha+".npz")
  if not other.is_file():raise ValueError("missing baseline for "+input_sha)
  with np.load(f,allow_pickle=False) as a,np.load(other,allow_pickle=False) as b:
   if str(a["input_sha"])!=input_sha or str(b["input_sha"])!=input_sha or str(a["library_sha"])!=scalar_sha or str(b["library_sha"])!=original_sha:raise ValueError("cache metadata mismatch")
   x,y=a["decoded"],b["decoded"]
   if x.shape!=y.shape or not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError("shape or finite check failed")
   delta=np.abs(x-y)
   rows.append({"input_sha256":input_sha,"values":int(x.size),"exact_values":int((x==y).sum()),"max_abs":float(delta.max())})
 record.update(state="completed",samples=len(rows),values=sum(r["values"] for r in rows),
  exact_values=sum(r["exact_values"] for r in rows),exact_images=sum(r["values"]==r["exact_values"] for r in rows),
  max_abs=max(r["max_abs"] for r in rows),rows=rows,
  updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
except Exception as e:
 record.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save()
raise SystemExit(0 if record["state"]=="completed" else 1)
