#!/usr/bin/env python3
import datetime,hashlib,json,os,re,time
from pathlib import Path
import numpy as np

p=Path(__file__).resolve().parent
base=p.parent.parent
out=p/"summary_220.json"
def save(data):
 tmp=out.with_suffix(".tmp")
 tmp.write_text(json.dumps(data,indent=2)+"\n")
 os.replace(tmp,out)
def live(pid,needle):
 try:
  return needle.encode() in Path("/proc/%d/cmdline"%pid).read_bytes()
 except FileNotFoundError:
  return False
record={"state":"waiting","scope":"same 220 RF inputs; whole-model FP32 HLS RTL co-simulation; not board or physical timing"}
save(record)
while True:
 state=(p/"status.txt").read_text().strip()
 if state=="cosim_passed": break
 if state in ("cosim_failed","synthesis_failed","csim_failed","missing_synthesis"):
  record.update(state="not_completed",upstream=state);save(record);raise SystemExit(1)
 if not live(34969,str(p/"launch.sh")):
  record.update(state="launcher_missing",upstream=state);save(record);raise SystemExit(1)
 time.sleep(60)
text=(p/"cosim.log").read_text(errors="replace")
matches=re.findall(r"RESULT samples=220 scores=2420 exact=(\d+) top1=(\d+) max_abs=([0-9.eE+\-]+) mean_abs=([0-9.eE+\-]+) errors=(\d+)",text)
if not matches: record.update(state="missing_postcheck_result");save(record);raise SystemExit(1)
exact,top1,maxerr,meanerr,errors=matches[-1]
with np.load(base/"rf/heldout220.npz") as data:
 x=data["x"].astype(np.float32)[:,:,None,:].copy()
 labels=data["y"].astype(np.int64)
expected=np.frombuffer((p/"expected.bin").read_bytes(),dtype=np.float32).reshape(220,11)
old=json.loads((base/"engines/allo-rf-squarepool-20261212/result.json").read_text())
if hashlib.sha256(x.tobytes()).hexdigest()!=old["input_sha256"] or hashlib.sha256(expected.tobytes()).hexdigest()!=old["fp32_output_sha256"]:
 record.update(state="reference_hash_mismatch");save(record);raise SystemExit(1)
if int(top1)!=220 or int(errors)!=0:
 record.update(state="rtl_reference_mismatch");save(record);raise SystemExit(1)
record.update(state="completed",samples=220,scores=2420,rtl_exact_scores=int(exact),rtl_top1_matches_reference=int(top1),
 max_abs_error=float(maxerr),mean_abs_error=float(meanerr),reference_and_rtl_correct=int((expected.argmax(axis=1)==labels).sum()),
 label_evidence="Same top1 on every input; labels from heldout220; not over-the-air or independent training-test evaluation.",
 input_sha256=old["input_sha256"],reference_sha256=old["fp32_output_sha256"],
 cosim_log_sha256=hashlib.sha256((p/"cosim.log").read_bytes()).hexdigest(),
 cosim_time=(p/"cosim_time.txt").read_text(),updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
save(record)
