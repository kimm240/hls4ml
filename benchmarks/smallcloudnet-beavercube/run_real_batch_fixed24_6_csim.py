from pathlib import Path
import json, os, subprocess, time
import numpy as np

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
project = root / 'hls4ml_real_sample2_fixed24_6_diagnostic_20261210'
out = root / 'hls4ml_real_batch_fixed24_6_csim_20261210'
out.mkdir(exist_ok=False)
(out / 'tb_data').mkdir()
(out / 'weights').symlink_to(project / 'firmware/weights')
(out / 'csim.exe').symlink_to(project / 'smallcloud_prj/solution1/csim/build/csim.exe')
data = np.load(root / 'cloudsen_real_batch_32.npz')
x, y = data['input'], data['fp32']
for name, value in [('tb_input_features.dat', x), ('tb_output_predictions.dat', y)]:
    np.savetxt(out / 'tb_data' / name, value.reshape(len(value), -1), fmt='%.9g')
start = time.monotonic()
status = dict(status='running', samples=len(x), scope='partial fixed<24,6> typedef widening; host C simulation, not FPGA latency')
(out / 'result.json').write_text(json.dumps(status, indent=2))
with (out / 'csim.log').open('w') as log:
    p = subprocess.run(['./csim.exe'], cwd=out, stdout=log, stderr=subprocess.STDOUT)
status.update(exit_code=p.returncode, wall_seconds=time.monotonic() - start)
if p.returncode == 0:
    try:
        got = np.loadtxt(out / 'tb_data/csim_results.log').reshape(y.shape)
        ref_cls, got_cls = y.argmax(axis=1), got.argmax(axis=1)
        status['per_sample'] = [dict(index=i, pixel_agreement=float((ref_cls[i] == got_cls[i]).mean()),
            max_abs_error=float(np.max(np.abs(y[i] - got[i]))),
            mean_abs_error=float(np.mean(np.abs(y[i] - got[i])))) for i in range(len(x))]
        status['pixel_agreement'] = float((ref_cls == got_cls).mean())
        status['status'] = 'completed'
    except Exception as exc:
        status.update(status='parse_failed', error=repr(exc))
else:
    status['status'] = 'failed'
(out / 'result.json').write_text(json.dumps(status, indent=2) + '\n')
