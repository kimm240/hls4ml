from pathlib import Path
import json,os,subprocess,time
p=Path(__file__).resolve().parent;root=p.parent.parent
out=p/"cap32_queue.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,out)
def mem():
 return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
def alive(pid,marker):
 try:
  q=Path("/proc")/str(pid)
  return q.joinpath("stat").read_text().split()[2]!="Z" and marker in q.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
rec=root/"timing/yolo_verified_hls_host_compile.json"
save({"state":"waiting_original_compile"})
while True:
 d=json.loads(rec.read_text())
 if d.get("state") in ("completed","failed"):break
 if not alive(817549,b"timed_stage.py"):
  save({"state":"not_started","reason":"original compile handle missing without terminal record"});raise SystemExit(1)
 time.sleep(10)
while mem()<20*1024**2:
 save({"state":"waiting_for_memory","available_kib":mem(),"threshold_kib":20*1024**2})
 time.sleep(20)
env=os.environ.copy();env.update(PYTHONPATH=str(root/"upstream/hls4ml-worktrees/onnx-resize-static-nearest"),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
def run(stage,cmd,cwd=None):
 return subprocess.run(["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-hls-cap32","--stage",stage,"--record",str(root/f"timing/yolo_hls_cap32_{stage}.json"),"--log",str(root/f"timing/yolo_hls_cap32_{stage}.log"),"--cwd",str(cwd or root),"--","bash","-c",'ulimit -v 6291456; exec "$@"',"bounded",*map(str,cmd)],env=env,stdin=subprocess.DEVNULL).returncode
save({"state":"writing_source"})
rc=run("write",[root/"hls4ml-isolated-py312/bin/python",p/"write_verified_hls_cap32.py"])
if rc:
 save({"state":"failed","stage":"write","exit_code":rc});raise SystemExit(rc)
while mem()<20*1024**2:
 save({"state":"waiting_for_memory_before_compile","available_kib":mem(),"threshold_kib":20*1024**2})
 time.sleep(20)
save({"state":"compiling"})
rc=run("host_compile",["bash","./build_lib.sh"],p/"verified_hls_graph_cap32_stream")
save({"state":"completed" if rc==0 else "failed","stage":"host_compile","exit_code":rc})
raise SystemExit(rc)
