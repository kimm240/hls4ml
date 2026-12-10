from pathlib import Path
import json, shutil, subprocess, time
import numpy as np

root = Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
src = root / 'hls4ml_fixed_names/generated_compact_fixed24'
real = root / 'hls4ml_real_satellite_fixed24_20261210'
dst = root / 'hls4ml_real_satellite_fixed32_diagnostic_20261210'
assert json.loads((real / 'result.json').read_text())['status'] == 'completed'
dst.mkdir(exist_ok=False)
shutil.copytree(src / 'firmware', dst / 'firmware')
for name in ('build_prj.tcl', 'project.tcl', 'resnet50_test.cpp'):
    shutil.copy2(src / name, dst / name)
(dst / 'tb_data').mkdir()
for name in ('tb_input_features.dat', 'tb_output_predictions.dat'):
    shutil.copy2(real / 'tb_data' / name, dst / 'tb_data' / name)
defs = dst / 'firmware/defines.h'
s = defs.read_text()
count = s.count('ap_fixed<24,12>')
assert count == 57, count
defs.write_text(s.replace('ap_fixed<24,12>', 'ap_fixed<32,12>'))
(dst / 'build_opt.tcl').write_text('array set opt { reset 0 csim 1 synth 0 cosim 0 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n')
record = dict(status='running', scope='one exploratory OOD satellite input; partial fixed-precision diagnostic, C sim only',
              baseline='24,12', diagnostic='32,12', changed_typedefs=count, other_types='unchanged')
(dst / 'result.json').write_text(json.dumps(record, indent=2))
t = time.monotonic()
with (dst / 'csim.log').open('w') as log:
    p = subprocess.run(['bash', '-c', 'source /tools/Xilinx/Vitis/2024.2/settings64.sh; ulimit -s unlimited; vitis_hls -f build_prj.tcl'],
                       cwd=dst, stdout=log, stderr=subprocess.STDOUT)
record.update(exit_code=p.returncode, wall_seconds=time.monotonic()-t)
try:
    if p.returncode:
        raise RuntimeError('Vitis HLS C simulation failed')
    ref = np.loadtxt(dst / 'tb_data/tb_output_predictions.dat').reshape(-1)
    got = np.loadtxt(dst / 'tb_data/csim_results.log').reshape(-1)
    assert ref.size == got.size == 1000
    record.update(status='completed', cpu_class=int(ref.argmax()), hls_class=int(got.argmax()),
                  max_abs_error=float(np.max(np.abs(got-ref))), mean_abs_error=float(np.mean(np.abs(got-ref))))
except Exception as exc:
    record.update(status='failed', error=repr(exc))
(dst / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
