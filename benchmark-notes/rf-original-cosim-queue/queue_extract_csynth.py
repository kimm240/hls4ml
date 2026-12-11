from pathlib import Path
import datetime,hashlib,json,os,time,traceback,xml.etree.ElementTree as ET
p=Path(__file__).resolve().parent;out=p/"csynth_audit.json";status=p/"guarded_build_status.json";project=p/"project"
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
def alive():
 try:
  q=Path("/proc/4474");return q.joinpath("stat").read_text().split()[2]!="Z" and b"guarded_build.py" in q.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
result={"state":"waiting_synthesis","enqueued_utc":now(),"scope":"original full-model RF hls4ml synthesis report on xc7z020 at 40ns; not routed or board inference"};save(result)
while True:
 try:s=json.loads(status.read_text())
 except (FileNotFoundError,json.JSONDecodeError):time.sleep(5);continue
 if s.get("state") in ("completed","failed"):break
 if not alive():result.update(state="inconclusive",reason="guard not live, no terminal status",ended_utc=now());save(result);raise SystemExit(1)
 time.sleep(20)
if s["state"]!="completed":result.update(state="not_started",reason="synthesis failed",synthesis_status=s,ended_utc=now());save(result);raise SystemExit(1)
try:
 report=project/"rfint_prj/solution1/syn/report/rfint_csynth.xml";xml=ET.parse(report).getroot()
 def get(path):
  e=xml.find(path);return None if e is None or e.text is None else e.text.strip()
 part=get("./UserAssignments/Part");clock=get("./UserAssignments/TargetClockPeriod");assert part and part.replace("-","").lower()=="xc7z020clg4001" and abs(float(clock)-40)<1e-6,(part,clock)
 per="./PerformanceEstimates/SummaryOfOverallLatency/";area="./AreaEstimates/Resources/";avail="./AreaEstimates/AvailableResources/"
 result.update(state="completed",ended_utc=now(),report_sha256=hashlib.sha256(report.read_bytes()).hexdigest(),part=part,target_clock_ns=clock,estimated_clock_ns=get("./PerformanceEstimates/SummaryOfTimingAnalysis/EstimatedClockPeriod"),latency_cycles={k:get(per+k) for k in ("Best-caseLatency","Average-caseLatency","Worst-caseLatency","Interval-min","Interval-max")},estimated_resources={k:get(area+k) for k in ("LUT","FF","DSP","BRAM_18K","URAM")},available_resources={k:get(avail+k) for k in ("LUT","FF","DSP","BRAM_18K","URAM")},synthesis_exit_code=s.get("exit_code"),synthesis_wall_seconds=s.get("wall_seconds"),synthesis_child_user_cpu_seconds=s.get("child_user_cpu_seconds"),limitations=["HLS resource and latency estimates are not routed results or board measurements", "synthesis wall includes manual pauses, swapping and concurrent load; external overrides make original pause counter unreliable", "RTL co-simulation and physical execution are separate pending gates", "check wide-port warnings and implementation constraints independently"])
except Exception as e:result.update(state="failed",ended_utc=now(),error=repr(e),traceback=traceback.format_exc())
save(result)
if result["state"]!="completed":raise SystemExit(1)
