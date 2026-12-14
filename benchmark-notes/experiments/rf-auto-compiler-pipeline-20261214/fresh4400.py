import os,json,time,datetime,hashlib,traceback,ctypes
from pathlib import Path
import numpy as np,onnxruntime as ort
p=Path(__file__).parent;base=p.parent.parent
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
"scope":"same FP32 RF raw ONNX Runtime CPU versus generated hls4ml native C++ on 4400 inputs",
"limits":["host-only numerical check, not RTL or board","same corpus subset, not generalization","agent-authored compiler pipeline with candidate patches","CPU timing excludes preprocessing, model loading and FPGA transfer","shared x86 host"]}
def save():
 q=p/"fresh4400.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"fresh4400.json")
save();t=time.monotonic()
try:
 allowed=sorted(os.sched_getaffinity(0));cpu=allowed[-1];os.sched_setaffinity(0,{cpu})
 data=np.load(base/"rf/legacy13_fresh4400.npz");x=data["x"].astype(np.float32).copy();labels=data["y"]
 assert x.shape==(4400,2,128) and labels.shape==(4400,)
 raw=base/"rf/hls4ml_squarepool_fp32_20261214/rf_squarepool_fp32.onnx"
 libfiles=list((p/"project/firmware").glob("rf_auto-*.so"));assert len(libfiles)==1
 lib=ctypes.CDLL(str(libfiles[0]));fn=lib.rf_auto_float
 ptr=ctypes.POINTER(ctypes.c_float);fn.argtypes=[ptr,ptr];fn.restype=None
 hls_in=x[:,:,None,:].transpose(0,2,3,1).copy();out=np.empty((4400,11),dtype=np.float32)
 for i in range(20):fn(hls_in[i].ctypes.data_as(ptr),out[i].ctypes.data_as(ptr))
 times=[];t0=time.monotonic()
 for i in range(len(x)):
  a=time.perf_counter_ns();fn(hls_in[i].ctypes.data_as(ptr),out[i].ctypes.data_as(ptr));times.append(time.perf_counter_ns()-a)
 d["hls_cpu_4400_seconds"]=time.monotonic()-t0
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
 sess=ort.InferenceSession(str(raw),opts,providers=["CPUExecutionProvider"]);q=x[:,:,None,:].copy();t0=time.monotonic()
 ref=np.concatenate([sess.run(None,{"input":q[i:i+1]})[0] for i in range(len(q))])
 d["onnx_cpu_4400_seconds"]=time.monotonic()-t0
 diff=np.abs(out-ref);arr=np.asarray(times,dtype=np.float64)/1e6
 d.update(samples=4400,scores=int(out.size),cpu_affinity=cpu,
 input_sha256=hashlib.sha256(x.tobytes()).hexdigest(),onnx_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),library_sha256=hashlib.sha256(libfiles[0].read_bytes()).hexdigest(),
 top1_agreement=int(np.sum(out.argmax(1)==ref.argmax(1))),exact_scores=int(np.sum(out==ref)),
 max_abs_error=float(diff.max()),mean_abs_error=float(diff.mean()),
 labels_correct_hls=int(np.sum(out.argmax(1)==labels)),labels_correct_onnx=int(np.sum(ref.argmax(1)==labels)),
 hls_native_median_ms=float(np.median(arr)),hls_native_p95_ms=float(np.percentile(arr,95)))
 np.savez_compressed(p/"fresh4400_outputs.npz",hls=out,onnx=ref)
 d["state"]="passed" if np.isfinite(out).all() and d["top1_agreement"]==4400 and d["max_abs_error"]<1e-4 else "mismatch"
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
