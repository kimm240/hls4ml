from pathlib import Path
import json,subprocess,time
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18')
src=root/'hls4ml_pool_compiler24/generated_compact'
base=root/'hls4ml_pool_compiler24/ten_class_real_retry_20261210'
out=root/'hls4ml_pool_compiler24/precision32_sample16_20261210';out.mkdir(exist_ok=False)
status=out/'result.json';r={'status':'preparing','scope':'one held-out EuroSAT image; partial precision diagnostic, native HLS C simulation only','sample_index':16,'baseline':'24,12','diagnostic':'32,12','other_types':'unchanged'};status.write_text(json.dumps(r,indent=2)+'\n')
t=time.monotonic()
try:
 with subprocess.Popen(['tar','--exclude=eurosat_resnet18_prj','--exclude=tb_data','--exclude=*.log','-cf','-','.'],cwd=src,stdout=subprocess.PIPE) as tar:
  z=subprocess.run(['tar','-xf','-','-C',str(out)],stdin=tar.stdout);tar.stdout.close();rc=tar.wait()
  if rc or z.returncode:raise RuntimeError('project copy failed')
 defs=out/'firmware/defines.h';s=defs.read_text();count=s.count('ap_fixed<24,12>')
 if count!=25:raise ValueError(f'expected 25 typedefs, found {count}')
 defs.write_text(s.replace('ap_fixed<24,12>','ap_fixed<32,12>'))
 (out/'tb_data').mkdir()
 for name in ('tb_input_features.dat','tb_output_predictions.dat'):
  with (base/'tb_data'/name).open() as f: line=f.readline()
  (out/'tb_data'/name).write_text(line)
 r.update(status='running',changed_typedefs=count,setup_seconds=time.monotonic()-t);status.write_text(json.dumps(r,indent=2)+'\n')
 t=time.monotonic()
 with (out/'csim.log').open('w') as log:
  proc=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh; ulimit -s unlimited; ulimit -v 12582912; vitis_hls -f build_prj.tcl'],cwd=out,stdout=log,stderr=subprocess.STDOUT)
 r.update(exit_code=proc.returncode,wall_seconds=time.monotonic()-t)
 if proc.returncode:raise RuntimeError('Vitis HLS C simulation failed')
 got=np.loadtxt(out/'tb_data/csim_results.log').reshape(10)
 cpu=np.load(root/'test_cpu_outputs.npz')['logits'][16].reshape(10)
 baseline=np.loadtxt(base/'tb_data/csim_results.log').reshape(-1,10)[0]
 delta=np.abs(got-cpu);base_delta=np.abs(baseline-cpu)
 r.update(status='completed',cpu_class=int(cpu.argmax()),baseline_class=int(baseline.argmax()),diagnostic_class=int(got.argmax()),baseline_max_abs_error=float(base_delta.max()),diagnostic_max_abs_error=float(delta.max()),baseline_mean_abs_error=float(base_delta.mean()),diagnostic_mean_abs_error=float(delta.mean()))
except Exception as e:r.update(status='failed',error=repr(e))
status.write_text(json.dumps(r,indent=2)+'\n')
