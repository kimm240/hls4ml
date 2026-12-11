from pathlib import Path
import hashlib,json,os,subprocess,time,traceback
import numpy as np
p=Path(__file__).resolve().parent;r=p.parent;out=p/"random_int8_1024";out.mkdir(exist_ok=False);(out/"tb_data").mkdir()
source=p/"extreme32";exe=source/"rfint_prj/solution1/csim/build/csim.exe";ref=r/"direct_integer8_finn_matched_20261210/native_batch"
(out/"weights").symlink_to(source/"firmware/weights",target_is_directory=True)
rng=np.random.default_rng(20261211);x=rng.integers(-128,128,size=(1024,2,1,128),dtype=np.int16)
# Include saturation-heavy cases while keeping all inputs in the exact INT8 domain.
x[512:768]=rng.choice(np.array([-128,-127,-1,0,1,126,127],dtype=np.int16),size=(256,2,1,128))
x[768:]=rng.choice(np.array([-128,127],dtype=np.int16),size=(256,2,1,128))
np.savetxt(out/"reference_inputs.txt",x.reshape(1024,-1),fmt="%d")
result={"state":"running","scope":"1024 deterministic synthetic INT8 frames; existing HLS C simulation executable versus existing native integer reference; no RTL or FPGA inference", "seed":20261211,"samples":1024,"input_sha256":hashlib.sha256(x.astype(np.int8).tobytes()).hexdigest(),"hls_executable_sha256":hashlib.sha256(exe.read_bytes()).hexdigest(),"native_reference_sha256":hashlib.sha256(ref.read_bytes()).hexdigest(),"limitations":["existing reference and HLS C sim do not prove equivalence for all INT8 inputs", "HLS executable is reused; no new compilation or synthesis timing", "synthetic stimuli do not measure model accuracy"]}
def save():
 t=out/"result.tmp";t.write_text(json.dumps(result,indent=2)+"\n");os.replace(t,out/"result.json")
save()
try:
 with (out/"reference_inputs.txt").open("rb") as f,(out/"reference_outputs.txt").open("wb") as g:
  t=time.monotonic();subprocess.run([str(ref)],stdin=f,stdout=g,check=True);result["reference_wall_seconds"]=time.monotonic()-t
 y=np.loadtxt(out/"reference_outputs.txt",dtype=np.int64).reshape(1024,11)
 np.savetxt(out/"tb_data/tb_input_features.dat",x.transpose(0,2,3,1).reshape(1024,256),fmt="%d")
 np.savetxt(out/"tb_data/tb_output_predictions.dat",y,fmt="%d")
 with (out/"csim.log").open("w") as log:
  t=time.monotonic();proc=subprocess.run([str(exe)],cwd=out,stdout=log,stderr=subprocess.STDOUT);result["hls_csim_wall_seconds"]=time.monotonic()-t
 if proc.returncode:raise RuntimeError(f"csim exit {proc.returncode}")
 got=np.loadtxt(out/"tb_data/csim_results.log").reshape(1024,11);diff=np.abs(got-y)
 result.update(state="completed" if not np.any(diff) else "mismatch",exit_code=proc.returncode,total=int(diff.size),matched=int(np.count_nonzero(diff==0)),mismatched_samples=int(np.count_nonzero((diff!=0).any(axis=1))),max_abs_error=float(diff.max()),reference_output_sha256=hashlib.sha256(y.astype("<i8").tobytes()).hexdigest())
except Exception as e:result.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save();print(json.dumps(result,indent=2));raise SystemExit(0 if result["state"]=="completed" else 1)
