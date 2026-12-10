from pathlib import Path
import json, subprocess, time
import numpy as np

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
src = root / 'hls4ml_serial_broadcast_compact_20261210'
out = root / 'hls4ml_serial_broadcast_real_sample2_20261210'
previous = json.loads((src / 'comparison.json').read_text())
assert previous['status'] == 'completed' and previous['previous_csim_exact']
out.mkdir(exist_ok=False)
(out / 'tb_data').mkdir()
(out / 'weights').symlink_to(src / 'firmware/weights')
(out / 'csim.exe').symlink_to(src / 'smallcloud_prj/solution1/csim/build/csim.exe')
d = np.load(root / 'cloudsen_real_batch_32.npz')
for key, name in [('input', 'tb_input_features.dat'), ('fp32', 'tb_output_predictions.dat')]:
    np.savetxt(out / 'tb_data' / name, d[key][2].reshape(1, -1), fmt='%.9g')
record = dict(status='running', scope='one exploratory real input, serial and compact constants, host C simulation')
(out / 'result.json').write_text(json.dumps(record, indent=2))
start = time.monotonic()
with (out / 'csim.log').open('w') as log:
    p = subprocess.run(['bash', '-c', 'source /tools/Xilinx/Vitis/2024.2/settings64.sh; ulimit -s unlimited; ./csim.exe'], cwd=out, stdout=log, stderr=subprocess.STDOUT)
record.update(exit_code=p.returncode, wall_seconds=time.monotonic() - start)
try:
    if p.returncode:
        raise RuntimeError('C simulation failed')
    got = np.loadtxt(out / 'tb_data/csim_results.log').reshape(4,32,32)
    baseline = np.loadtxt(root / 'hls4ml_real_batch_csim_20261210/tb_data/csim_results.log').reshape(8,4,32,32)[2]
    cpu = d['fp32'][2]
    record.update(status='completed', baseline_text_exact=bool(np.array_equal(got,baseline)),
                  baseline_max_abs=float(np.max(np.abs(got-baseline))),
                  cpu_pixel_agreement=float((got.argmax(0)==cpu.argmax(0)).mean()),
                  cpu_max_abs=float(np.max(np.abs(got-cpu))))
except Exception as exc:
    record.update(status='failed', error=repr(exc))
(out / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
