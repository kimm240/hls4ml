#!/usr/bin/env python3
from pathlib import Path
import datetime,json,os,time,traceback
import numpy as np
p=Path(__file__).resolve().parent;base=p.parent
original=base/"lut8192_same96_eval/cache"
oldsha="2ad074b44f1863c5f102be231574eb957378648aeac66ba3599990cc30648aec"
newsha="6d8c585a9f25426e91a4315440ec32a26617aac9c3bbb35284522baeb3f58d84"
out=p/"decoded_incremental.json";rows={}
def save(state,**extra):
 record={"state":state,"scope":"completed matching cached CPU-decoded outputs only; partial and not 96-image mAP, RTL or FPGA",
         "samples":len(rows),"exact_images":sum(x["values"]==x["exact_values"] for x in rows.values()),
         "max_abs":max((x["max_abs"] for x in rows.values()),default=None),"rows":list(rows.values()),
         "updated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),**extra}
 t=out.with_suffix(".tmp");t.write_text(json.dumps(record,indent=2)+"\n");os.replace(t,out)
def alive():
 try:return str(base/"launch_scalar96_20261214.sh").encode() in Path("/proc/394299/cmdline").read_bytes()
 except FileNotFoundError:return False
try:
 while True:
  for f in sorted((p/"cache").glob("*_"+newsha+".npz")):
   h=f.name.split("_")[0]
   if h in rows:continue
   other=original/(h+"_"+oldsha+".npz")
   if not other.is_file():raise ValueError("missing original cache for "+h)
   with np.load(f,allow_pickle=False) as a,np.load(other,allow_pickle=False) as b:
    if str(a["input_sha"])!=h or str(b["input_sha"])!=h or str(a["library_sha"])!=newsha or str(b["library_sha"])!=oldsha:raise ValueError("metadata mismatch "+h)
    x,y=a["decoded"],b["decoded"]
    if x.shape!=y.shape or not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError("shape/nonfinite "+h)
    rows[h]={"input_sha256":h,"values":int(x.size),"exact_values":int((x==y).sum()),"max_abs":float(np.max(np.abs(x-y)))}
  state=(p/"launcher_status.txt").read_text().strip()
  if state=="completed":save("evaluation_completed");break
  if state=="failed":save("evaluation_failed");break
  if not alive():save("launcher_missing",upstream=state);break
  save("running")
  time.sleep(60)
except Exception as e:
 save("error",error=repr(e),traceback=traceback.format_exc());raise
