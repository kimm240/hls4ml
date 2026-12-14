import os,time,json,hashlib,ctypes,platform,datetime,traceback
from pathlib import Path
import numpy as np
import onnxruntime as ort
root=Path("/home/user/ai-toolchain-benchmark-20261208")
p=root/"rf/hls4ml_squarepool_fp32_20261214"
out=Path(__file__).parent
d={"state":"running","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"same RF FP32 weights and 220 inputs; batch 1 host CPU only","limits":["ORT Python API includes output allocation; ctypes includes Python to C transition and hls4ml bridge conversions","NCHW to NHWC transpose is precomputed and excluded","shared host was running other FPGA jobs; latency is not an isolated CPU benchmark","hls4ml generated C++ is software simulation, not FPGA latency","FP32 model differs from integer board model","not agent development time"]}
try:
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
 model=p/"rf_squarepool_fp32.onnx"
 sess=ort.InferenceSession(str(model),sess_options=opts,providers=["CPUExecutionProvider"])
 x=np.load(root/"rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].copy()
 nhwc=x.transpose(0,2,3,1).copy()
 paths={k:next((p/name/"firmware").glob("rf_square-*.so")) for k,name in [("hls4ml_parallel","hls4ml_integration_csim"),("hls4ml_stream","hls4ml_stream_fix_csim")]}
 fun={}
 for k,path in paths.items():
  lib=ctypes.CDLL(str(path));f=lib.rf_square_float
  f.argtypes=[ctypes.POINTER(ctypes.c_float),ctypes.POINTER(ctypes.c_float)];f.restype=None
  fun[k]=(lib,f)
 def call(k,i):
  if k=="onnxruntime":return sess.run(None,{"input":x[i:i+1]})[0].reshape(11)
  y=np.empty(11,dtype=np.float32)
  fun[k][1](nhwc[i].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
  return y
 names=["onnxruntime","hls4ml_parallel","hls4ml_stream"]
 for k in names:
  for i in range(10):call(k,i)
 ts={k:[] for k in names};ys={k:[] for k in names}
 # Rotate execution order per sample to reduce systematic order bias.
 for i in range(len(x)):
  for j in range(len(names)):
   k=names[(i+j)%len(names)];t=time.perf_counter_ns();y=call(k,i);dt=time.perf_counter_ns()-t
   ts[k].append(dt/1e6);ys[k].append(y.copy())
 ref=np.asarray(ys["onnxruntime"])
 d.update(model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),input_sha256=hashlib.sha256(x.tobytes()).hexdigest(),shared_objects_sha256={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in paths.items()},hostname=platform.node(),processor=platform.processor(),loadavg=os.getloadavg(),thread_count=1,samples=len(x),warmup_per_backend=10,backends={})
 for k in names:
  a=np.asarray(ts[k]);y=np.asarray(ys[k]);diff=np.abs(y-ref)
  d["backends"][k]={"median_ms":float(np.median(a)),"p05_ms":float(np.percentile(a,5)),"p95_ms":float(np.percentile(a,95)),"min_ms":float(a.min()),"max_ms":float(a.max()),"top1_vs_onnx":int((y.argmax(1)==ref.argmax(1)).sum()),"max_abs_vs_onnx":float(diff.max())}
  if not np.isfinite(y).all() or d["backends"][k]["top1_vs_onnx"]!=220 or diff.max()>=1e-4:raise ValueError("correctness check failed for "+k)
 np.savez_compressed(out/"timings_ms.npz",**{k:np.asarray(v) for k,v in ts.items()})
 d["state"]="passed"
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
(out/"result.json").write_text(json.dumps(d,indent=2)+"\n");print(json.dumps(d,indent=2))
if d["state"]!="passed":raise SystemExit(1)
