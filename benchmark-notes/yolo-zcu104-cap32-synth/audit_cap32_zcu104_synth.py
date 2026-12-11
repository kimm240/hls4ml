from pathlib import Path
import datetime,hashlib,json,os,time,traceback,xml.etree.ElementTree as ET
p=Path(__file__).resolve().parent;root=p.parent.parent
proj=p/"hls_cap32_poolfix_zcu104_synth_20261211";status=p/"cap32_zcu104_synth_queue.json";out=p/"cap32_zcu104_synth_audit.json"
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(v):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(v,indent=2)+"\n");os.replace(q,out)
def alive(pid):
 try:
  f=Path("/proc")/str(pid)
  return f.joinpath("stat").read_text().split()[2]!="Z" and b"queue_cap32_zcu104_synth.py" in f.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
result={"state":"waiting","enqueued_utc":now(),"scope":"full YOLOv5n raw-head HLS synthesis report integrity audit; cap32 C simulation numerically differs from FP32; no FPGA execution, routed timing, decode or NMS"};save(result)
while True:
 try:s=json.loads(status.read_text())
 except (FileNotFoundError,json.JSONDecodeError):time.sleep(5);continue
 if s.get("state") in ("completed","failed","not_started"):break
 if not alive(828654):result.update(state="inconclusive",reason="queue process not live and no terminal status",ended_utc=now());save(result);raise SystemExit(1)
 time.sleep(20)
if s["state"]!="completed":result.update(state="not_started",reason="queue did not complete successfully",queue_status=s,ended_utc=now());save(result);raise SystemExit(1)
try:
 manifest=json.loads((proj/"benchmark_manifest.json").read_text());weights=json.loads((proj/"weight_hashes.json").read_text());files={**manifest["files"],**weights["files"]}
 bad=[n for n,h in files.items() if hashlib.sha256((proj/n).read_bytes()).hexdigest()!=h];assert not bad,("project changed",bad)
 report=proj/"myproject_prj/solution1/syn/report/myproject_csynth.xml";xml=ET.parse(report).getroot()
 def get(path):
  e=xml.find(path);return None if e is None or e.text is None else e.text.strip()
 part=get("./UserAssignments/Part");clock=get("./UserAssignments/TargetClockPeriod");assert part==manifest["part"] and abs(float(clock)-float(manifest["target_clock_ns"]))<1e-6,(part,clock)
 timing=root/"timing/yolo_cap32_zcu104_synth.json";t=json.loads(timing.read_text());assert t["state"]=="completed" and t["exit_code"]==0
 perf="./PerformanceEstimates/SummaryOfOverallLatency/";area="./AreaEstimates/Resources/"
 result.update(state="completed",ended_utc=now(),report_sha256=hashlib.sha256(report.read_bytes()).hexdigest(),model_sha256=manifest["model_sha256"],verified_input_files=len(files),part=part,target_clock_ns=clock,estimated_clock_ns=get("./PerformanceEstimates/SummaryOfTimingAnalysis/EstimatedClockPeriod"),latency_cycles={k:get(perf+k) for k in ("Best-caseLatency","Average-caseLatency","Worst-caseLatency","Interval-min","Interval-max")},estimated_resources={k:get(area+k) for k in ("LUT","FF","DSP","BRAM_18K","URAM")},timed_stage=t,limitations=["HLS estimates are not routed utilization or observed FPGA latency","Known cap32 numerical mismatch; correctness is not established","CPU decode and NMS excluded"])
except Exception as e:result.update(state="failed",ended_utc=now(),error=repr(e),traceback=traceback.format_exc())
save(result)
if result["state"]!="completed":raise SystemExit(1)
