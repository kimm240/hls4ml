from pathlib import Path
import hashlib,json,os,subprocess,time
p=Path(__file__).resolve().parent;root=p.parent.parent
project=p/"hls_cap32_poolfix_zcu104_synth_20261211";out=p/"cap32_zcu104_synth_queue.json"
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,out)
def mem():return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
manifest=json.loads((project/"benchmark_manifest.json").read_text())
weights=json.loads((project/"weight_hashes.json").read_text())
all_hashes={**manifest["files"],**weights["files"]}
for name,digest in all_hashes.items():
 if hashlib.sha256((project/name).read_bytes()).hexdigest()!=digest:
  save({"state":"not_started","reason":"project hash mismatch","file":name});raise SystemExit(1)
while mem()<24*1024**2:
 save({"state":"waiting_for_memory","available_kib":mem(),"threshold_kib":24*1024**2})
 time.sleep(30)
save({"state":"running","part":manifest["part"],"target_clock_ns":manifest["target_clock_ns"],"known_numerical_mismatch":True})
env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
cmd=["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-cap32-zcu104","--stage","hls-synthesis","--record",str(root/"timing/yolo_cap32_zcu104_synth.json"),"--log",str(root/"timing/yolo_cap32_zcu104_synth.log"),"--cwd",str(project),"--","bash","-c",'ulimit -c 0; ulimit -v 12582912; exec nice -n 10 "$@"',"bounded","/tools/Xilinx/Vitis_HLS/2024.2/bin/vitis_hls","-f","build_prj.tcl"]
rc=subprocess.run(cmd,env=env,stdin=subprocess.DEVNULL).returncode
save({"state":"completed" if rc==0 else "failed","exit_code":rc,"part":manifest["part"],"target_clock_ns":manifest["target_clock_ns"],"known_numerical_mismatch":True})
raise SystemExit(rc)
