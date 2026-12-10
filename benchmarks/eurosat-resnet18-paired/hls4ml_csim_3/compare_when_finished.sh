#!/bin/bash
while kill -0 1395170 2>/dev/null; do sleep 20; done
/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python - <<'PY'
import json
from pathlib import Path
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18')
scratch=root/'hls4ml/csim_unlimited_stack'
result={'status':'inconclusive','scope':'manual native HLS C simulation; three held-out images',
        'indices':[0,79,159]}
try:
    log=(scratch/'run.log').read_text()
    if 'EXIT=0' not in log.splitlines():
        raise ValueError('native testbench did not exit successfully')
    actual=np.loadtxt(scratch/'tb_data/csim_results.log',dtype=np.float64).reshape(-1,10)
    expected=np.load(root/'test_cpu_outputs.npz')['logits'][result['indices']]
    if actual.shape != expected.shape or actual.shape != (3,10):
        raise ValueError(f'unexpected shape {actual.shape}')
    if not np.isfinite(actual).all():
        raise ValueError('non-finite outputs')
    result.update(status='compared',
        max_abs_error=float(np.max(np.abs(actual-expected))),
        mean_abs_error=float(np.mean(np.abs(actual-expected))),
        top1_equal=(actual.argmax(1)==expected.argmax(1)).tolist(),
        hls_top1=actual.argmax(1).tolist(),cpu_top1=expected.argmax(1).tolist())
except Exception as exc:
    result['error']=str(exc)
(scratch/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2),flush=True)
if result['status']!='compared' or not all(result['top1_equal']):
    raise SystemExit(1)
PY
