from pathlib import Path
import datetime,hashlib,json,os,shutil,subprocess,time,traceback
p=Path(__file__).resolve().parent;root=p.parent.parent
source=p/"project";out=p/"rtl_cosim3_original_20261211";out.mkdir(exist_ok=True)
status=out/"status.json"
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(d):
 q=status.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,status)
def alive(pid):
 try:
  q=Path("/proc")/str(pid)
  return q.joinpath("stat").read_text().split()[2]!="Z" and b"guarded_build.py" in q.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
def mem():return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
d={"state":"waiting_synthesis","enqueued_utc":now(),"scope":"original hls4ml RF full-model RTL cosimulation, first three existing reference inputs; target xc7z020 at 25MHz; excludes synthesis"}
save(d)
while True:
 s=json.loads((p/"guarded_build_status.json").read_text())
 if s.get("state")=="completed":break
 if s.get("state")=="failed":
  d.update(state="not_started",reason="original synthesis failed");save(d);raise SystemExit(1)
 if not alive(4474):
  d.update(state="not_started",reason="synthesis guard missing without terminal state");save(d);raise SystemExit(1)
 time.sleep(20)
report=source/"rfint_prj/solution1/syn/report/rfint_csynth.rpt"
if not report.is_file():
 d.update(state="not_started",reason="synthesis report missing");save(d);raise SystemExit(1)
while mem()<30*1024**2:
 d.update(state="waiting_memory",available_kib=mem(),threshold_kib=30*1024**2);save(d);time.sleep(30)
try:
 d.update(state="copying_project",copy_started_utc=now());save(d);t=time.monotonic()
 project=out/"project";shutil.copytree(source,project)
 d["project_copy_wall_seconds"]=time.monotonic()-t
 d["synthesis_report_sha256"]=hashlib.sha256(report.read_bytes()).hexdigest()
 tb=project/"tb_data"
 for name in ("tb_input_features.dat","tb_output_predictions.dat"):
  lines=(tb/name).read_text().splitlines()
  assert len(lines)>=3,(name,len(lines))
  (tb/name).write_text(chr(10).join(lines[:3])+chr(10))
  d[name+"_sha256"]=hashlib.sha256((tb/name).read_bytes()).hexdigest()
 (project/"build_opt.tcl").write_text("array set opt { reset 0 csim 0 synth 0 cosim 1 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }"+chr(10))
 d.update(state="running",started_utc=now());save(d)
 env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
 cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","rf-hls4ml-original-cosim3","--stage","rtl-cosim","--record",str(root/"timing/rf_hls4ml_original_cosim3.json"),"--log",str(root/"timing/rf_hls4ml_original_cosim3.log"),"--cwd",str(project),"--","bash","-c",'ulimit -c 0; ulimit -v 12582912; exec nice -n 10 "$@"',"bounded","/tools/Xilinx/Vitis_HLS/2024.2/bin/vitis_hls","-f","build_prj.tcl"]
 rc=subprocess.run(cmd,env=env,stdin=subprocess.DEVNULL).returncode
 log=(root/"timing/rf_hls4ml_original_cosim3.log").read_text(errors="replace")
 rpt=project/"rfint_prj/solution1/sim/report/rfint_cosim.rpt"
 rtl=tb/"rtl_cosim_results.log"
 ok=rc==0 and rpt.is_file() and any("Verilog" in line and "Pass" in line for line in rpt.read_text(errors="replace").splitlines()) and rtl.is_file()
 exact=0
 if ok:
  got=[float(x) for x in rtl.read_text().split()]
  expected=[int(x) for x in (tb/"tb_output_predictions.dat").read_text().split()]
  exact=sum(x==y for x,y in zip(got,expected))
  ok=len(got)==len(expected)==33 and exact==33
 d.update(state="completed" if ok else "failed",exit_code=rc,ended_utc=now(),rtl_report_present=rpt.is_file(),rtl_output_present=rtl.is_file(),expected_values=33,exact_values=exact)
except Exception as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save(d)
if d["state"]!="completed":raise SystemExit(1)
