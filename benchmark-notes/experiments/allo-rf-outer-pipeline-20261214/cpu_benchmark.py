from pathlib import Path
import os,sys,json,time,hashlib,platform,traceback,datetime
import numpy as np
import torch
base=Path("/home/user/ai-toolchain-benchmark-20261208"); p=Path(__file__).parent
work=base/"engines/allo-rf-squarepool-20261212"
sys.path.insert(0,str(work));from rf_square_pool_model import NetSquare
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"limits":["remote x86 host CPU, not Zynq ARM","single pinned CPU thread on shared host","forward call only, excludes dataset load, tensor creation, preprocess and FPGA transfers","host timings are not FPGA inference or independent agent development times","same 220 samples, not generalization"]}
def save():
 q=p/"result.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"result.json")
save()
try:
 allowed=sorted(os.sched_getaffinity(0)); cpu=allowed[-1];os.sched_setaffinity(0,{cpu})
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 model=NetSquare().eval();weight=work/"weights.pt";model.load_state_dict(torch.load(weight,map_location="cpu",weights_only=True))
 x=np.load(base/"rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].copy()
 ref=np.load(work/"outputs.npz")["fp32"]
 old=json.loads((work/"result.json").read_text())
 assert hashlib.sha256(x.tobytes()).hexdigest()==old["input_sha256"]
 assert hashlib.sha256(ref.tobytes()).hexdigest()==old["fp32_output_sha256"]
 tensors=[torch.from_numpy(x[i:i+1]) for i in range(220)]
 samples=[];out=[]
 with torch.inference_mode():
  for i in range(20):model(tensors[i])
  for rep in range(5):
   this=[]
   for i,tensor in enumerate(tensors):
    before=time.perf_counter_ns();y=model(tensor);after=time.perf_counter_ns()
    samples.append((rep,i,after-before));this.append(y.numpy().copy())
   out.append(np.concatenate(this))
 final=out[-1];diff=np.abs(final-ref);agree=int(np.sum(final.argmax(1)==ref.argmax(1)))
 assert np.isfinite(final).all() and agree==220 and float(diff.max())<=1e-4
 durations=np.asarray([v[2] for v in samples],dtype=np.float64)/1e6
 (p/"timings.csv").write_text("repeat,sample,forward_ns"+chr(10)+"".join(f"{a},{b},{c}"+chr(10) for a,b,c in samples))
 np.save(p/"output.npy",final)
 cpuinfo=Path("/proc/cpuinfo").read_text();name=next((line.split(":",1)[1].strip() for line in cpuinfo.splitlines() if line.startswith("model name")),"unknown")
 d.update(state="passed",cpu_model=name,cpu_affinity=cpu,cpu_available_list=allowed,torch_version=torch.__version__,
 device="cpu",intraop_threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
 input_sha256=old["input_sha256"],weights_sha256=old["weights_sha256"],reference_output_sha256=old["fp32_output_sha256"],
 samples=220,repeats=5,measured_calls=len(samples),warmup_calls=20,
 median_ms=float(np.median(durations)),p05_ms=float(np.percentile(durations,5)),p95_ms=float(np.percentile(durations,95)),
 minimum_ms=float(durations.min()),maximum_ms=float(durations.max()),top1_agreement=agree,
 max_abs_error=float(diff.max()),mean_abs_error=float(diff.mean()))
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
