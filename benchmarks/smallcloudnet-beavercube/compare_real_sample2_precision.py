import json
from pathlib import Path
import numpy as np

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
d = np.load(root / 'cloudsen_real_batch_32.npz')
ref = d['fp32'][2]
label, valid = d['label'][2], d['valid'][2]
rows = (root / 'hls4ml_real_batch_csim_20261210/tb_data/csim_results.log').read_bytes().split(b'\n')[:-1]
assert len(rows) >= 3
base = np.fromstring(rows[2].decode(), sep=' ').reshape(4, 32, 32)
wide = np.loadtxt(root / 'hls4ml_real_sample2_fixed24_diagnostic_20261210/tb_data/csim_results.log').reshape(4, 32, 32)
results = {}
for name, y in [('cpu_fp32', ref), ('hls_16_6', base), ('hls_partial_24_12', wide)]:
    pred = y.argmax(0)
    results[name] = dict(cpu_pixel_agreement=float((pred == ref.argmax(0)).mean()),
                         labeled_pixel_agreement=float((pred[valid] == label[valid]).mean()),
                         mean_abs_logit_error=float(np.abs(y-ref).mean()),
                         max_abs_logit_error=float(np.abs(y-ref).max()))
result = dict(scope='one exploratory real CloudSEN12+ image, not dataset accuracy',
              caveat='Preprocessing and training overlap uncertain; 69 typedefs widened, other types unchanged',
              sample_index=2, results=results)
out = root / 'hls4ml_real_sample2_fixed24_diagnostic_20261210/precision_comparison.json'
out.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
