from pathlib import Path
import json,shutil,subprocess,time
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208')
original=root/'rf/direct_rtl_integer8_220_20261210'
fixture=root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32'
out=root/'rf/direct_rtl_integer8_synthetic_edge32_20261210'
out.mkdir(exist_ok=False)
record={'status':'preparing','scope':'32 synthetic INT8 inputs including extremes; QONNX vs native HLS and direct RTL'}
(out/'result.json').write_text(json.dumps(record,indent=2))
try:
 for p in original.glob('*.mem'):shutil.copy2(p,out/p.name)
 shutil.copy2(original/'rf_integer8_rtl.sv',out/'rf_integer8_rtl.sv')
 s=(original/'tb.sv').read_text().replace('sample<220','sample<32').replace('TEST_PASS 220 inputs, 2420 integer outputs match validated native reference','TEST_PASS 32 inputs, 352 integer outputs match QONNX reference')
 (out/'tb.sv').write_text(s)
 shutil.copy2(fixture/'inputs.txt',out/'inputs.txt');shutil.copy2(fixture/'qonnx_reference.txt',out/'expected.txt')
 expected=np.loadtxt(out/'expected.txt',dtype=np.int64).reshape(32,11)
 for name,path in [('dynamic',root/'rf/direct_integer8_finn_matched_20261210/native_batch'),('static',root/'rf/direct_integer8_static_bounds_20261210/native_batch')]:
  with (out/'inputs.txt').open('rb') as fin,(out/(name+'_native.txt')).open('wb') as fout:
   proc=subprocess.run([str(path)],stdin=fin,stdout=fout,cwd=out)
  if proc.returncode:raise RuntimeError(f'{name} native failed {proc.returncode}')
  values=np.loadtxt(out/(name+'_native.txt'),dtype=np.int64).reshape(32,11)
  record[name+'_native_matched']=int(np.count_nonzero(values==expected))
  if not np.array_equal(values,expected):raise RuntimeError(f'{name} native differs from QONNX')
 record.update(status='rtl_running',rtl_start=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
 (out/'result.json').write_text(json.dumps(record,indent=2)+'\n')
 t=time.monotonic()
 script='''set -e
source /tools/Xilinx/Vivado/2024.2/settings64.sh
xvlog --sv rf_integer8_rtl.sv tb.sv > xvlog.log 2>&1
xelab tb -s rf_edge32_tb > xelab.log 2>&1
xsim rf_edge32_tb -runall > xsim.log 2>&1
'''
 proc=subprocess.run(['bash','-c',script],cwd=out,stdout=(out/'driver.log').open('w'),stderr=subprocess.STDOUT)
 log=(out/'xsim.log').read_text(errors='replace') if (out/'xsim.log').exists() else ''
 record.update(exit_code=proc.returncode,rtl_wall_seconds=time.monotonic()-t,rtl_samples_passed=log.count('outputs=11 matched'),status='completed' if proc.returncode==0 and 'TEST_PASS 32 inputs' in log else 'failed')
except Exception as e:record.update(status='failed',error=repr(e))
(out/'result.json').write_text(json.dumps(record,indent=2)+'\n')
