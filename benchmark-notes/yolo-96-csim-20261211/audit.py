from pathlib import Path
import json,os,statistics,time,traceback
p=Path(__file__).resolve().parent;out=p/"lut8192_same96_eval"/"result_96_audited.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,out)
def alive(pid):
 try:
  q=Path("/proc")/str(pid)
  return q.joinpath("stat").read_text().split()[2]!="Z" and b"queue_lut8192_same96.py" in q.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
save({"state":"waiting_for_full96"})
while True:
 d=json.loads((p/"lut8192_same96_queue.json").read_text())
 if d.get("state")=="completed":break
 if d.get("state")=="failed":
  save({"state":"not_started","reason":"full96 evaluation failed","stage":d.get("stage")});raise SystemExit(1)
 if not alive(825998):
  save({"state":"not_started","reason":"evaluation queue handle missing"});raise SystemExit(1)
 time.sleep(30)
try:
 d=json.loads((p/"lut8192_same96_eval/result_96.json").read_text())
 smoke=json.loads((p/"lut8192_same96_eval/result_smoke.json").read_text())
 assert d["state"]=="completed" and d["processed_hls"]==96
 h=d["hls_csim"]
 mixed=h.pop("reported_preprocess_inference_nms_ms",None)
 h["mixed_cached_live_profile_omitted"]=mixed is not None
 h["wall_seconds_scope"]="full evaluation including cached and newly computed frames, not per-frame performance"
 byhash={x["input_sha256"]:x for x in smoke.get("frame_timings",[])}
 byhash.update({x["input_sha256"]:x for x in d.get("frame_timings",[])})
 vals=[v["hls_csim_seconds"] for v in byhash.values()]
 d["hls_csim_timing"]={"scope":"actual uncached HLS host C-simulation calls, excludes preprocessing, decode and NMS; loaded host; not FPGA latency","distinct_input_count":len(vals),"median_seconds":statistics.median(vals) if vals else None,"min_seconds":min(vals) if vals else None,"max_seconds":max(vals) if vals else None,"cache_hits_in_full_evaluation":d["hls_cache_hits"],"complete_96_frame_timing":len(vals)==96}
 d["audit_note"]="mAP is for 96 training-subset images, not held-out accuracy; never interpret a mixed cached/live profiler as 96 inference timings"
 save(d)
except Exception as e:
 save({"state":"failed","error":repr(e),"traceback":traceback.format_exc()});raise
