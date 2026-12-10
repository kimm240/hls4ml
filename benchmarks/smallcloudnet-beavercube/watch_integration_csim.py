from pathlib import Path
import json, time
import numpy as np

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
p = root / 'hls4ml_deconv_no_monkeypatch_compact_20261210'
while not (p / 'csim_end_utc.txt').exists():
    time.sleep(15)
log = (p / 'csim_no_monkeypatch.log').read_text(errors='replace')
result = dict(scope='one synthetic image, no monkeypatch, compact buffer; C simulation only')
try:
    if 'EXIT=0' not in log:
        raise RuntimeError('C simulation exited nonzero; inspect csim_no_monkeypatch.log')
    ref = np.load(root / 'synthetic_32_fixture.npz')['output']
    got = np.loadtxt(p / 'tb_data/csim_results.log').reshape(ref.shape)
    previous = np.loadtxt(root / 'hls4ml_deconv_compact/tb_data/csim_results.log').reshape(ref.shape)
    result.update(status='completed', cpu_pixel_agreement=float((got.argmax(1)==ref.argmax(1)).mean()),
                  cpu_max_abs=float(np.max(np.abs(got-ref))), previous_csim_max_abs=float(np.max(np.abs(got-previous))),
                  previous_csim_exact=bool(np.array_equal(got,previous)))
except Exception as exc:
    result.update(status='failed', error=repr(exc))
(p / 'comparison.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
