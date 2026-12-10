from pathlib import Path
import json,subprocess,time
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'engines/scalehls-qor-nonaffine'
res=p/'rf_patched_native_result.json'
r={'status':'compiling','scope':'ScaleHLS whole RF generated C++, not RTL or FPGA'}
res.write_text(json.dumps(r,indent=2)+'\n')
if r['status']!='completed':raise SystemExit(1)
harness='''#include <ap_int.h>\n#include <iostream>\nvoid rf_integer8(ap_int<8> input[256], ap_int<32> output[11]);\nint main(){while(true){ap_int<8> x[256];ap_int<32> y[11];int v;if(!(std::cin>>v))break;x[0]=v;for(int i=1;i<256;i++){if(!(std::cin>>v))return 2;x[i]=v;}rf_integer8(x,y);for(int i=0;i<11;i++)std::cout<<y[i].to_int()<<(i==10?"\\n":" ");}}\n'''
(p/'rf_patched_tb.cpp').write_text(harness)
t=time.monotonic()
with (p/'rf_patched_compile.log').open('w') as log:
 proc=subprocess.run(['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/'rf_patched_dce_generated.cpp'),str(p/'rf_patched_tb.cpp'),'-o',str(p/'rf_patched_native')],cwd=p,stdout=log,stderr=subprocess.STDOUT)
r.update(compile_exit=proc.returncode,compile_seconds=time.monotonic()-t)
if proc.returncode:
 r.update(status='compile_failed');res.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
r.update(status='running');res.write_text(json.dumps(r,indent=2)+'\n')
try:
 for label,inp,expected,n in [
  ('real220',root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt',root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt',220),
  ('synthetic32',root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/inputs.txt',root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/qonnx_reference.txt',32)]:
  start=time.monotonic()
  with inp.open('rb') as fi,(p/f'rf_patched_{label}_out.txt').open('wb') as fo,(p/f'rf_patched_{label}.log').open('w') as log:
   proc=subprocess.run([str(p/'rf_patched_native')],stdin=fi,stdout=fo,stderr=log,cwd=p)
  if proc.returncode:raise RuntimeError(f'{label} exit {proc.returncode}')
  a=np.loadtxt(p/f'rf_patched_{label}_out.txt',dtype=np.int64).reshape(n,11)
  b=np.loadtxt(expected,dtype=np.int64).reshape(n,11)
  d=np.abs(a-b)
  r[label]={'matched':int(np.count_nonzero(d==0)),'total':int(d.size),'max_abs_error':int(d.max()),'wall_seconds':time.monotonic()-start}
 r['status']='completed' if all(r[label]['matched']==r[label]['total'] for label in ('real220','synthetic32')) else 'mismatch'
except Exception as e:r.update(status='failed',error=repr(e))
res.write_text(json.dumps(r,indent=2)+'\n')
