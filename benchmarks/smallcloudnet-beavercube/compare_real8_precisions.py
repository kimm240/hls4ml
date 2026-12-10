from pathlib import Path
import json
import numpy as np

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
d = np.load(root / 'cloudsen_real_batch_32.npz')
cpu = d['fp32'].argmax(1)
label, valid = d['label'], d['valid'].astype(bool)
paths = {'fixed16_6': root / 'hls4ml_real_batch_csim_20261210',
         'partial_fixed24_6': root / 'hls4ml_real_batch_fixed24_6_csim_20261210'}
r = dict(scope='same eight exploratory CloudSEN12+ ROIs, full-model host C simulation',
         caveat='approximate preprocessing, unknown training overlap; partial typedef changes; not dataset accuracy or RTL',
         images=8, results={})
for name, path in paths.items():
    status = json.loads((path / 'result.json').read_text())
    assert status['status'] == 'completed' and status['exit_code'] == 0
    out = np.loadtxt(path / 'tb_data/csim_results.log').reshape(d['fp32'].shape)
    pred = out.argmax(1)
    r['results'][name] = dict(cpu_pixel_agreement=float((pred == cpu).mean()),
        label_pixel_agreement=float((pred[valid] == label[valid]).mean()),
        cpu_agreement_by_image=[float((pred[i] == cpu[i]).mean()) for i in range(8)],
        label_agreement_by_image=[float((pred[i][valid[i]] == label[i][valid[i]]).mean()) for i in range(8)],
        max_abs_logit_error=float(np.max(np.abs(out - d['fp32']))),
        mean_abs_logit_error=float(np.mean(np.abs(out - d['fp32']))), wall_seconds=status['wall_seconds'])
target = root / 'real8_precision_comparison_20261210.json'
target.write_text(json.dumps(r, indent=2) + '\n')
print(json.dumps(r, indent=2))
