#!/bin/bash
root=/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/hls4ml_safe_names
cd "$root/generated_compact" || exit 1
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
ulimit -s unlimited
ulimit -v 12582912
/usr/bin/time -p vitis_hls -f build_prj.tcl > "$root/csim_compact.log" 2>&1
rc=$?
echo "EXIT=$rc" >> "$root/csim_compact.log"
if [ "$rc" != 0 ]; then exit "$rc"; fi
/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python - <<'PY'
import json
from pathlib import Path
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18')
work=root/'hls4ml_safe_names'
expected=np.load(root/'test_cpu_outputs.npz')['logits'][[0,79,159]]
actual=np.loadtxt(work/'generated_compact/tb_data/csim_results.log').reshape(-1,10)
assert actual.shape==expected.shape==(3,10) and np.isfinite(actual).all()
r={'scope':'diagnostic compact-buffer hls4ml C simulation vs FP32 CPU; 3 held-out images',
'indices':[0,79,159],'top1_equal':(actual.argmax(1)==expected.argmax(1)).tolist(),
'hls_top1':actual.argmax(1).tolist(),'cpu_top1':expected.argmax(1).tolist(),
'max_abs_error':float(np.max(np.abs(actual-expected))),'mean_abs_error':float(np.mean(np.abs(actual-expected)))}
(work/'compact_comparison.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
PY
