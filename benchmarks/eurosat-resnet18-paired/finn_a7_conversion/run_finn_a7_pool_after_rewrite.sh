#!/bin/bash
set -u
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18 || exit 1
while kill -0 1435922 2>/dev/null; do sleep 10; done
set +u
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
set -u
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export PYTHONPATH=/home/user/ai-toolchain-benchmark-20261208/finn-im2col-worktree/src:${PYTHONPATH:-}
export FINN_BUILD_DIR=/home/user/ai-toolchain-benchmark-20261208/finn_build_eurosat_perchannel_a7_pool
export NUM_DEFAULT_WORKERS=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
py=/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python
"$py" - <<'PY'
import json,math
d=json.load(open('finn_perchannel_a7/rewrite_attempt.json'))
assert d['status']=='rewritten_samples_compared',d
assert len(d['checks'])==3 and all(x['top1_equal'] and math.isfinite(x['max_abs_error']) and x['max_abs_error']<0.1 for x in d['checks']),d
PY
rc=$?
if [ "$rc" != 0 ]; then echo 'SKIP: rewrite validation failed'; exit "$rc"; fi
/usr/bin/time -p "$py" finn_pool_rewrite_perchannel_a7.py > finn_perchannel_a7_pool.log 2>&1
"$py" - <<'PY'
import json,math
d=json.load(open('finn_perchannel_a7/pool_rewrite_attempt.json'))
assert d['status']=='rewritten_samples_compared',d
assert len(d['checks'])==3 and all(x['top1_equal'] and math.isfinite(x['max_abs_error']) and x['max_abs_error']<0.1 for x in d['checks']),d
PY
rc=$?
if [ "$rc" != 0 ]; then echo 'SKIP: pool rewrite validation failed'; exit "$rc"; fi
/usr/bin/time -p "$py" finn_pool_rewrite_hw_attempt_perchannel_a7.py > finn_perchannel_a7_pool_hw.log 2>&1
"$py" - <<'PY'
import json
d=json.load(open('finn_perchannel_a7/pool_rewrite_hw_attempt.json'))
assert d['status']=='converted',d
print('FINN_A7_HW_CONVERSION_PASS')
PY
