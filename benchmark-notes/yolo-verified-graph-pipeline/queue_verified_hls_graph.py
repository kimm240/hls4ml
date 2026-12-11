from pathlib import Path
import json,os,time,subprocess
p=Path(__file__).resolve().parent
root=p.parent.parent
status=p/"verified_hls_graph_queue.json"
def save(d):
 tmp=status.with_suffix(".tmp")
 tmp.write_text(json.dumps(d,indent=2)+chr(10))
 os.replace(tmp,status)
def alive(pid):
 try:
  path=Path("/proc")/str(pid)
  return path.joinpath("stat").read_text().split()[2]!="Z" and b"queue_forkfixed_hls_config.py" in path.joinpath("cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):return False
def mem_available():
 return int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:")))
save({"state":"waiting_for_verified_model_and_config"})
while True:
 cfgfile=p/"forkfixed_hls_config_queue.json"
 if cfgfile.exists():
  cfg=json.loads(cfgfile.read_text())
  if cfg.get("state")=="completed":break
  if cfg.get("state") in ("failed","not_started"):
   save({"state":"not_started","reason":"validated model or HLS config did not pass","config_state":cfg.get("state")})
   raise SystemExit(1)
 if not alive(806832):
  save({"state":"not_started","reason":"config queue process ended without successful config"})
  raise SystemExit(1)
 time.sleep(10)
ver=json.loads((p/"channels_last_forkfixed_qonnx_result.json").read_text())
if ver.get("state")!="completed":
 save({"state":"not_started","reason":"full-graph QONNX output validation is not complete"});raise SystemExit(1)
threshold=20*1024*1024
while mem_available()<threshold:
 save({"state":"waiting_for_memory","available_kib":mem_available(),"threshold_kib":threshold})
 time.sleep(20)
save({"state":"starting","available_kib":mem_available()})
env=os.environ.copy()
env.update(PYTHONPATH=str(root/"upstream/hls4ml-worktrees/onnx-resize-static-nearest"),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-verified-hls-graph","--stage","graph-generation","--record",str(root/"timing/yolo_verified_hls_graph.json"),"--log",str(root/"timing/yolo_verified_hls_graph.log"),"--","bash","-c",'ulimit -v 6291456; exec "$@"',"bounded",str(root/"hls4ml-isolated-py312/bin/python"),str(p/"generate_verified_hls_graph.py")]
proc=subprocess.run(cmd,env=env,stdin=subprocess.DEVNULL)
save({"state":"completed" if proc.returncode==0 else "failed","exit_code":proc.returncode})
raise SystemExit(proc.returncode)
