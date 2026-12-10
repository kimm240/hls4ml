#!/bin/bash
root=/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/hls4ml_safe_names
cd "$root/generated_compact_fixed24" || exit 1
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
ulimit -s unlimited
ulimit -v 12582912
/usr/bin/time -p vitis_hls -f build_prj.tcl > "$root/csim_compact_fixed24.log" 2>&1
rc=$?
echo "EXIT=$rc" >> "$root/csim_compact_fixed24.log"
if [ "$rc" != 0 ]; then exit "$rc"; fi
/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python - <<'PY'
import json
from pathlib import Path
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18')
work=root/'hls4ml_safe_names'
expected=np.load(root/'test_cpu_outputs.npz')['logits'][0]
actual=np.loadtxt(work/'generated_compact_fixed24/tb_data/csim_results.log').reshape(-1)
assert actual.shape==expected.shape==(10,) and np.isfinite(actual).all()
r={'scope':'first held-out image; compact-buffer C sim, ap_fixed<24,12> replacement vs FP32; no RTL',
'index':0,'top1_equal':bool(actual.argmax()==expected.argmax()),'hls_top1':int(actual.argmax()),
'cpu_top1':int(expected.argmax()),'max_abs_error':float(np.max(np.abs(actual-expected))),
'mean_abs_error':float(np.mean(np.abs(actual-expected)))}
(work/'compact_fixed24_comparison.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
PY
