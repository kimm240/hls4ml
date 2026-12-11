from pathlib import Path
import json,os,subprocess,time,traceback
p=Path(__file__).resolve().parent;root=p.parent.parent;out=p/"cap32_scalar_equivalence_queue.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,out)
def mem():return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
while mem()<18*1024**2:
 save({"state":"waiting_for_memory","available_kib":mem(),"threshold_kib":18*1024**2});time.sleep(20)
save({"state":"running","stage":"old_buffer_csim"})
env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-cap32-scalar-equivalence","--stage","old-buffer-csim","--record",str(root/"timing/yolo_cap32_old_buffer_recheck.json"),"--log",str(root/"timing/yolo_cap32_old_buffer_recheck.log"),"--","bash","-c",'ulimit -c 0; ulimit -v 6291456; exec nice -n 10 "$@"',"bounded",str(root/"hls4ml-isolated-py312/bin/python"),str(p/"run_cap32_poolfix_recheck.py")]
rc=subprocess.run(cmd,env=env,stdin=subprocess.DEVNULL).returncode
if rc:
 save({"state":"failed","stage":"old_buffer_csim","exit_code":rc});raise SystemExit(rc)
try:
 import numpy as np
 a=np.load(p/"cap32_poolfix_recheck_outputs_one.npz");b=np.load(p/"cap32_scalar_outputs_one.npz")
 heads=[]
 for i in range(3):
  x=a[f"head{i}"];y=b[f"head{i}"]
  assert x.shape==y.shape
  heads.append({"head":i,"values":int(x.size),"exact_values":int(np.count_nonzero(x==y)),"max_abs":float(np.max(np.abs(x-y)))})
 result={"state":"completed" if all(h["exact_values"]==h["values"] for h in heads) else "mismatch","scope":"one image; old vs scalar MaxPool HLS host C simulation outputs; identical cap32 model; no FPGA result","heads":heads}
 (p/"cap32_scalar_equivalence_result.json").write_text(json.dumps(result,indent=2)+chr(10))
 save(result)
 if result["state"]!="completed":raise SystemExit(1)
except Exception as e:
 save({"state":"failed","error":repr(e),"traceback":traceback.format_exc()});raise
