from pathlib import Path
import ctypes,json,os,time,platform
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208')
libpath=root/'rf/scalehls_integer8_full_probe_20261210/native.so'
inpath=root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt'
refpath=root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt'
out=root/'rf/same_integer_cpu_timing_20261210';out.mkdir(exist_ok=False)
inputs=np.loadtxt(inpath,dtype=np.int8).reshape(220,256)
ref=np.loadtxt(refpath,dtype=np.int32).reshape(220,11)
result={'status':'running','scope':'native C++ same quantized RF graph, x86 CPU; kernel-only, no transfer or preprocessing; host shared','threads':1,'warmup_calls':10,'measured_calls':660}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
try:
 allowed=sorted(os.sched_getaffinity(0));cpu=allowed[-1];os.sched_setaffinity(0,{cpu});result['pinned_cpu']=cpu
 lib=ctypes.CDLL(str(libpath));f=lib.rf_integer8;f.argtypes=[ctypes.POINTER(ctypes.c_int8),ctypes.POINTER(ctypes.c_int32)]
 actual=np.empty((220,11),dtype=np.int32)
 for i in range(10): f(inputs[i].ctypes.data_as(ctypes.POINTER(ctypes.c_int8)),actual[i].ctypes.data_as(ctypes.POINTER(ctypes.c_int32)))
 elapsed=[]
 for i in range(660):
  j=i%220;ip=inputs[j].ctypes.data_as(ctypes.POINTER(ctypes.c_int8));op=actual[j].ctypes.data_as(ctypes.POINTER(ctypes.c_int32))
  start=time.perf_counter_ns();f(ip,op);elapsed.append(time.perf_counter_ns()-start)
 d=np.abs(actual.astype(np.int64)-ref.astype(np.int64));vals=np.array(elapsed,dtype=np.float64)/1e6
 result.update(status='completed' if not d.any() else 'mismatch',matched_values=int(np.count_nonzero(d==0)),total_values=int(d.size),median_ms=float(np.median(vals)),p95_ms=float(np.percentile(vals,95)),min_ms=float(np.min(vals)),mean_ms=float(np.mean(vals)),machine=platform.machine())
 (out/'per_call_ns.txt').write_text('\n'.join(str(x) for x in elapsed)+'\n')
except Exception as e:result.update(status='failed',error=repr(e))
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
