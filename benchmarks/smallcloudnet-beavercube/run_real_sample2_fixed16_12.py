from pathlib import Path
import json, shutil, subprocess, time
import numpy as np

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
src = root / 'hls4ml_deconv_compact'
dst = root / 'hls4ml_real_sample2_fixed16_12_diagnostic_20261210'
dst.mkdir(exist_ok=False)
shutil.copytree(src / 'firmware', dst / 'firmware')
for name in ('build_prj.tcl', 'project.tcl', 'smallcloud_test.cpp'):
    shutil.copy2(src / name, dst / name)
(dst / 'tb_data').mkdir()
data = np.load(root / 'cloudsen_real_batch_32.npz')
for key, name in [('input', 'tb_input_features.dat'), ('fp32', 'tb_output_predictions.dat')]:
    np.savetxt(dst / 'tb_data' / name, data[key][2].reshape(1, -1), fmt='%.9g')
defs = dst / 'firmware/defines.h'
text = defs.read_text()
count = text.count('ap_fixed<16,6')
assert count == 69, count
defs.write_text(text.replace('ap_fixed<16,6', 'ap_fixed<16,12'))
(dst / 'build_opt.tcl').write_text('array set opt { reset 0 csim 1 synth 0 cosim 0 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n')
record = dict(status='running', scope='manual width diagnostic; other intermediate types unchanged; one real input',
              changed_typedefs=count, baseline='16,6', diagnostic='16,12')
(dst / 'result.json').write_text(json.dumps(record, indent=2))
t = time.monotonic()
with (dst / 'csim.log').open('w') as log:
    proc = subprocess.run(['bash', '-c', 'source /tools/Xilinx/Vitis/2024.2/settings64.sh; ulimit -s unlimited; vitis_hls -f build_prj.tcl'], cwd=dst, stdout=log, stderr=subprocess.STDOUT)
record.update(exit_code=proc.returncode, wall_seconds=time.monotonic()-t)
try:
    if proc.returncode:
        raise RuntimeError('Vitis HLS C simulation failed')
    got = np.loadtxt(dst / 'tb_data/csim_results.log').reshape(4, 32, 32)
    ref = data['fp32'][2]
    record.update(status='completed', pixel_agreement=float((got.argmax(0)==ref.argmax(0)).mean()),
                  max_abs_error=float(np.max(np.abs(got-ref))), mean_abs_error=float(np.mean(np.abs(got-ref))))
except Exception as exc:
    record.update(status='failed', error=repr(exc))
(dst / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
