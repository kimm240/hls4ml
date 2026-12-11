from pathlib import Path
import json,os,subprocess,time
p=Path(__file__).resolve().parent;root=p.parent.parent
out=p/"cap32_real_image_csim_queue.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,out)
def mem():return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
build=json.loads((p/"cap32_queue.json").read_text())
if build.get("state")!="completed":
 save({"state":"not_started","reason":"cap32 compile not successful"});raise SystemExit(1)
while mem()<18*1024**2:
 save({"state":"waiting_for_memory","available_kib":mem(),"threshold_kib":18*1024**2})
 time.sleep(20)
save({"state":"running"})
env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-cap32-real-image","--stage","host-csim","--record",str(root/"timing/yolo_cap32_real_image_csim.json"),"--log",str(root/"timing/yolo_cap32_real_image_csim.log"),"--","bash","-c",'ulimit -v 6291456; exec nice -n 10 "$@"',"bounded",str(root/"hls4ml-isolated-py312/bin/python"),str(p/"run_cap32_real_image_csim.py")]
rc=subprocess.run(cmd,env=env,stdin=subprocess.DEVNULL).returncode
save({"state":"completed" if rc==0 else "failed","exit_code":rc})
raise SystemExit(rc)
