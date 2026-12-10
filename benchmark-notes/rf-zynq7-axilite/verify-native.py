from pathlib import Path
import json,subprocess,time,numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208');p=root/'rf/zynq7_rf_axilite_20261210'
status=p/'native_full_result.json';r={'status':'running','scope':'host execution of xc7z020 AXI-Lite-source RF model; not HLS RTL or board'}
def save():status.write_text(json.dumps(r,indent=2)+'\n')
save()
try:
 source_tb=(root/'rf/scalehls_integer8_private_v2_lower_20261210/rf_patched_tb.cpp').read_text()
 before='void rf_integer8(ap_int<8> input[256], ap_int<32> output[11]);'
 if source_tb.count(before)!=1:raise RuntimeError('unexpected native harness declaration')
 tb=p/'native_batch_tb.cpp';tb.write_text(source_tb.replace(before,'void rf_integer8(const ap_int<8> input[256], ap_int<32> output[11]);'));binary=p/'native_batch'
 with (p/'native_batch_compile.log').open('w') as log:q=subprocess.run(['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/'rf_integer8.cpp'),str(tb),'-o',str(binary)],cwd=p,stdout=log,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('native compile failed')
 cases=[('rf220',root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt',root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt',220),('synthetic32',root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/inputs.txt',root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/qonnx_reference.txt',32)]
 for name,inp,expected,n in cases:
  with inp.open('rb') as fi,(p/(name+'_output.txt')).open('wb') as fo:q=subprocess.run([str(binary)],stdin=fi,stdout=fo,stderr=subprocess.PIPE,cwd=p)
  if q.returncode:raise RuntimeError(name+' exit '+str(q.returncode))
  a=np.loadtxt(p/(name+'_output.txt'),dtype=np.int64).reshape(n,11);b=np.loadtxt(expected,dtype=np.int64).reshape(n,11);d=np.abs(a-b)
  r[name]={'matched':int((d==0).sum()),'total':int(d.size),'max_abs_error':int(d.max())}
 r['status']='completed' if all(r[n]['matched']==r[n]['total'] for n in ('rf220','synthetic32')) else 'mismatch'
except Exception as e:r.update(status='failed',error=repr(e))
save()
