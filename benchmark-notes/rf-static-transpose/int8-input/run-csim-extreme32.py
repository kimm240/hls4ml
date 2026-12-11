from pathlib import Path
import json,shutil,subprocess,time,numpy as np
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
src=Path(__file__).resolve().parent/'project';out=Path(__file__).resolve().parent/'extreme32'
assert not out.exists();out.mkdir()
shutil.copytree(src/'firmware',out/'firmware')
for n in ('rfint_test.cpp','project.tcl','build_prj.tcl','build_opt.tcl'):shutil.copy2(src/n,out/n)
(out/'tb_data').mkdir()
fixture=r/'direct_rtl_integer8_synthetic_edge32_20261210'
x=np.loadtxt(fixture/'inputs.txt',dtype=np.int32).reshape(32,2,1,128)
y=np.loadtxt(fixture/'expected.txt',dtype=np.int64).reshape(32,11)
assert x.min()==-128 and x.max()==127
np.savetxt(out/'tb_data/tb_input_features.dat',x.transpose(0,2,3,1).reshape(32,-1),fmt='%d')
np.savetxt(out/'tb_data/tb_output_predictions.dat',y,fmt='%d')
start=time.monotonic()
with (out/'csim.log').open('x') as log:
 proc=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && ulimit -s unlimited && vitis_hls -f build_prj.tcl'],cwd=out,stdout=log,stderr=subprocess.STDOUT)
result={'state':'failed','scope':'hls4ml static transpose with INT8 input; 32 synthetic inputs including extremes; host C sim only','exit_code':proc.returncode}
try:
 if proc.returncode:raise RuntimeError('vitis_hls exit '+str(proc.returncode))
 got=np.loadtxt(out/'tb_data/csim_results.log').reshape(32,11)
 delta=np.abs(got-y)
 result.update(state='completed' if not np.any(delta) else 'failed',samples=32,total=int(delta.size),matched=int(np.count_nonzero(delta==0)),max_abs_error=float(delta.max()))
except Exception as e:result['error']=repr(e)
result['wall_seconds']=time.monotonic()-start
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
if result['state']!='completed':raise SystemExit(1)
