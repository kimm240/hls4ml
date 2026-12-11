from pathlib import Path
import hashlib,json,os,subprocess,time,traceback
p=Path(__file__).resolve().parent;root=p.parent.parent;proj=p/"cap64_lut8192_scalar_zcu104_20261211";out=p/"cap64_scalar_zcu104_queue.json";manifest=json.loads((proj/"manifest.json").read_text())
def save(d):
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
def mem():return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
def run(stage,cwd,cmd,limit):
 env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
 args=["python3",str(root/"timing/timed_stage.py"),"--run-id","yolo-cap64-scalar-zcu104","--stage",stage,"--record",str(root/f"timing/yolo_cap64_scalar_{stage}.json"),"--log",str(root/f"timing/yolo_cap64_scalar_{stage}.log"),"--cwd",str(cwd),"--","bash","-c",f"ulimit -c 0; ulimit -s 65536; ulimit -v {limit}; exec nice -n 12 \"$@\"","bounded"]+cmd
 return subprocess.run(args,env=env,stdin=subprocess.DEVNULL).returncode
def hashes():
 return all(hashlib.sha256((proj/n).read_bytes()).hexdigest()==h for n,h in manifest["source_files"].items())
try:
 assert hashes()
 while mem()<18*1024**2:save({"state":"waiting_memory_for_compile","available_kib":mem()});time.sleep(30)
 save({"state":"running","stage":"host_compile"});rc=run("host_compile",proj,["bash","build_lib.sh"],6291456)
 if rc:raise RuntimeError(f"host compile exit {rc}")
 save({"state":"running","stage":"one_image_equivalence"});rc=run("one_image_equivalence",proj,[str(root/".venv/bin/python"),str(p/"validate_cap64_scalar_zcu104.py")],6291456)
 if rc:raise RuntimeError(f"one-image equivalence exit {rc}")
 assert hashes()
 while True:
  prior=json.loads((p/"cap32_zcu104_synth_queue.json").read_text())
  if prior.get("state") in ("completed","failed","not_started") and mem()>=24*1024**2:break
  save({"state":"waiting_prior_build_and_memory","prior_state":prior.get("state"),"available_kib":mem()});time.sleep(30)
 save({"state":"running","stage":"hls_synthesis","precision":manifest["precision"],"part":manifest["part"]});rc=run("hls_synthesis",proj,["/tools/Xilinx/Vitis_HLS/2024.2/bin/vitis_hls","-f","build_prj.tcl"],12582912)
 report=proj/"myproject_prj/solution1/syn/report/myproject_csynth.xml"
 if rc or not report.is_file() or not hashes():raise RuntimeError(f"synthesis exit {rc}, report_present={report.is_file()}, hashes_ok={hashes()}")
 save({"state":"completed","stage":"hls_synthesis","report_sha256":hashlib.sha256(report.read_bytes()).hexdigest(),"limitations":["HLS estimate only; no routed implementation or RTL simulation", "one-image scalar buffer equivalence does not establish model accuracy"]})
except Exception as e:save({"state":"failed","error":repr(e),"traceback":traceback.format_exc()});raise
