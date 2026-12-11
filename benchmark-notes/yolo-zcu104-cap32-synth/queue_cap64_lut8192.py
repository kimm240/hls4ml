from pathlib import Path
import json,os,subprocess,time
p=Path(__file__).resolve().parent;root=p.parent.parent
out=p/"cap64_lut8192_queue.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,out)
def mem():return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
env=os.environ.copy();env.update(PYTHONPATH=str(root/"upstream/hls4ml-worktrees/stream-maxpool-overlap-pad"),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
def run(stage,cmd,cwd=None):
 return subprocess.run(["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-hls-cap64-lut8192","--stage",stage,"--record",str(root/f"timing/yolo_cap64_lut8192_{stage}.json"),"--log",str(root/f"timing/yolo_cap64_lut8192_{stage}.log"),"--cwd",str(cwd or root),"--","bash","-c",'ulimit -c 0; ulimit -s 65536; ulimit -v 6291456; exec nice -n 10 "$@"',"bounded",*map(str,cmd)],env=env,stdin=subprocess.DEVNULL).returncode
steps=[("write",[root/"hls4ml-isolated-py312/bin/python",p/"write_verified_hls_cap64_lut8192.py"],root),
       ("compile",["bash","./build_lib.sh"],p/"verified_hls_graph_cap64_lut8192_stream"),
       ("csim",[root/"hls4ml-isolated-py312/bin/python",p/"run_cap64_lut8192_real_image_csim.py"],root)]
for stage,cmd,cwd in steps:
 while mem()<18*1024**2:
  save({"state":"waiting_for_memory","next_stage":stage,"available_kib":mem(),"threshold_kib":18*1024**2})
  time.sleep(20)
 save({"state":"running","stage":stage})
 rc=run(stage,cmd,cwd)
 if rc:
  save({"state":"failed","stage":stage,"exit_code":rc});raise SystemExit(rc)
save({"state":"completed","stage":"csim"})
