from pathlib import Path
import json,subprocess,time
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'rf/hls4ml_integer8_finn_matched_20261210'
out=p/'synthetic_edge_32';out.mkdir(exist_ok=False)
r={'status':'running','scope':'32 synthetic INT8 inputs incl extreme values; QONNX vs generated hls4ml C simulation, not RTL'}
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
t=time.monotonic()
try:
 rng=np.random.default_rng(20261210)
 x=rng.integers(-128,128,size=(32,2,1,128),dtype=np.int16)
 x[0].fill(-128);x[1].fill(127);x[2]=np.where(np.arange(256).reshape(2,1,128)%2,-128,127);x[3]=np.arange(-128,128,dtype=np.int16).reshape(2,1,128)
 model=ModelWrapper(str(root/'rf/finn/rf_integer8_full.onnx'))
 expected=[]
 for sample in x:
  y=execute_onnx(model,{'input':sample.astype(np.float32)[None]})['output'].reshape(-1)
  if y.size!=11 or not np.equal(y,np.rint(y)).all():raise RuntimeError('non-integer reference output')
  expected.append(y.astype(np.int64))
 np.savetxt(out/'inputs.txt',x.reshape(32,256),fmt='%d');np.savetxt(out/'qonnx_reference.txt',np.asarray(expected),fmt='%d')
 r.update(status='reference_ready',reference_seconds=time.monotonic()-t)
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 src=p/'multithreshold_full_guarded_codegen';dst=out/'project';dst.mkdir()
 with subprocess.Popen(['tar','--exclude=rfint_prj','--exclude=tb_data','--exclude=*.log','--exclude=*_result.json','-cf','-','.'],cwd=src,stdout=subprocess.PIPE) as tar:
  extract=subprocess.run(['tar','-xf','-','-C',str(dst)],stdin=tar.stdout)
  tar.stdout.close(); tar_rc=tar.wait()
  if extract.returncode or tar_rc:raise RuntimeError('project copy failed')
 c=subprocess.run([str(root/'hls4ml-isolated-py312/bin/python'),str(p/'run_rf_csim_portable.py'),'--project',str(dst),'--inputs',str(out/'inputs.txt'),'--expected',str(out/'qonnx_reference.txt'),'--settings','/tools/Xilinx/Vitis/2024.2/settings64.sh','--samples','32'],cwd=out,stdout=(out/'csim_launcher.log').open('w'),stderr=subprocess.STDOUT)
 result=json.loads((dst/'portable_csim_result.json').read_text())
 r.update(status='completed' if c.returncode==0 and result['matched_values']==352 else 'failed',csim=result,total_seconds=time.monotonic()-t)
except Exception as e:r.update(status='failed',error=repr(e),total_seconds=time.monotonic()-t)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
