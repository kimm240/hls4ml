#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18
cd "$root" || exit 1
for pid in 1433194 1433320 1433322; do
 while kill -0 "$pid" 2>/dev/null; do sleep 10; done
done
/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python - <<'PY'
import json
from pathlib import Path
import numpy as np
root=Path('.')
runs={}
base=np.load(root/'finn_perchannel/fakequant_outputs.npz')
for bits in (4,5,6,7,8):
 d=root/('finn_perchannel' if bits==8 else f'finn_perchannel_a{bits}')
 summary=json.loads((d/'attempt.json').read_text())
 if summary['status']!='exported_qonnx':raise RuntimeError((bits,summary))
 arr=np.load(d/'fakequant_outputs.npz')
 if not np.array_equal(base['row_ids'],arr['row_ids']) or not np.array_equal(base['labels'],arr['labels']):
  raise ValueError(f'{bits}: samples or labels changed')
 runs[str(bits)]={k:summary[k] for k in ('fakequant_correct','fp32_correct','total','top1_agreement','max_abs_logit_error','mean_abs_logit_error','elapsed_seconds')}
out={'scope':'CPU fake-quantization, no QAT or FPGA; same checkpoint, input8, weight8, 100 calibration and 200 test images','runs':runs}
(root/'finn_activation_bit_comparison.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
PY
