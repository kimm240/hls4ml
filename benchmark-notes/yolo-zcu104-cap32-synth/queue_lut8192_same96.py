from pathlib import Path
import json,os,subprocess,time
p=Path(__file__).resolve().parent;root=p.parent.parent
out=p/"lut8192_same96_queue.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,out)
def mem():return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
while mem()<18*1024**2:
 save({"state":"waiting_for_memory","available_kib":mem(),"threshold_kib":18*1024**2})
 time.sleep(20)
env=os.environ.copy();env.update(PYTHONPATH=str(root/"yolo/cpu_eval_deps"),YOLOv5_AUTOINSTALL="False",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
def run(stage,limit):
 cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-lut8192-same96","--stage",stage,"--record",str(root/f"timing/yolo_lut8192_same96_{stage}.json"),"--log",str(root/f"timing/yolo_lut8192_same96_{stage}.log"),"--cwd",str(root/"upstream/yolov5"),"--","bash","-c",'ulimit -c 0; ulimit -s 65536; ulimit -v 10485760; exec nice -n 10 "$@"',"bounded",str(root/".venv/bin/python"),str(p/"evaluate_lut8192_same96.py"),"--limit",str(limit)]
 return subprocess.run(cmd,env=env,stdin=subprocess.DEVNULL).returncode
for stage,limit in [("smoke",1),("full96",96)]:
 save({"state":"running","stage":stage})
 rc=run(stage,limit)
 if rc:
  save({"state":"failed","stage":stage,"exit_code":rc});raise SystemExit(rc)
save({"state":"completed","stage":"full96"})
