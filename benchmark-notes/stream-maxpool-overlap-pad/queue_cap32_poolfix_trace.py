from pathlib import Path
import json,os,subprocess,time
p=Path(__file__).resolve().parent;root=p.parent.parent
out=p/"cap32_poolfix_trace_queue.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,out)
def mem():return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
while mem()<18*1024**2:
 save({"state":"waiting_for_memory","available_kib":mem(),"threshold_kib":18*1024**2})
 time.sleep(20)
save({"state":"running"})
env=os.environ.copy();env.update(PYTHONPATH=str(root/"upstream/hls4ml-worktrees/stream-maxpool-overlap-pad"),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",XILINX_HLS="/tools/Xilinx/Vitis/2024.2")
cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-cap32-poolfix-trace","--stage","selected-layer-trace","--record",str(root/"timing/yolo_cap32_poolfix_trace.json"),"--log",str(root/"timing/yolo_cap32_poolfix_trace.log"),"--","bash","-c",'ulimit -c 0; ulimit -v 6291456; exec nice -n 10 "$@"',"bounded",str(root/"hls4ml-isolated-py312/bin/python"),str(p/"run_cap32_poolfix_trace.py")]
rc=subprocess.run(cmd,env=env,stdin=subprocess.DEVNULL).returncode
save({"state":"completed" if rc==0 else "failed","exit_code":rc})
raise SystemExit(rc)
