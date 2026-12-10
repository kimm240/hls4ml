from pathlib import Path
import json
import numpy as np

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
out = root / 'hls4ml_real_batch_csim_20261210'
d = np.load(root / 'cloudsen_real_batch_32.npz')
cpu, label, valid = d['fp32'].argmax(1), d['label'], d['valid']
hls = np.loadtxt(out / 'tb_data/csim_results.log').reshape(d['fp32'].shape).argmax(1)
assert cpu.shape == hls.shape == label.shape == valid.shape == (8, 32, 32)
samples = []
for i in range(8):
    v = valid[i].astype(bool)
    samples.append(dict(index=i, valid_pixels=int(v.sum()), cpu_vs_hls=float((cpu[i] == hls[i]).mean()),
                        cpu_vs_label=float((cpu[i][v] == label[i][v]).mean()),
                        hls_vs_label=float((hls[i][v] == label[i][v]).mean())))
v = valid.astype(bool)
result = dict(scope='eight exploratory CloudSEN12+ ROIs, not a representative accuracy study',
              caveat='Preprocessing approximate; training overlap unverified; C simulation only',
              valid_pixels=int(v.sum()), cpu_vs_hls_all_pixels=float((cpu == hls).mean()),
              cpu_vs_label_valid=float((cpu[v] == label[v]).mean()),
              hls_vs_label_valid=float((hls[v] == label[v]).mean()), samples=samples)
(out / 'labeled_comparison.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
