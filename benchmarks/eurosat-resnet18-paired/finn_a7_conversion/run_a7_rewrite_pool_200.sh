#!/bin/bash
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export PYTHONPATH=/home/user/ai-toolchain-benchmark-20261208/finn-im2col-worktree/src:${PYTHONPATH:-}
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18 || exit 1
py=/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python
/usr/bin/time -p "$py" evaluate_perchannel_rewritten_a7.py > finn_perchannel_a7/rewrite_200.log 2>&1
rc=$?
echo "EXIT=$rc" >> finn_perchannel_a7/rewrite_200.log
[ "$rc" = 0 ] || exit "$rc"
"$py" - <<'PY'
import json
d=json.load(open('finn_perchannel_a7/rewrite_200_result.json'))
assert d['status']=='completed' and d['samples']==200,d
PY
[ $? = 0 ] || exit 1
/usr/bin/time -p "$py" evaluate_pool_rewrite_200_a7.py > finn_perchannel_a7/pool_rewrite_200.log 2>&1
rc=$?
echo "EXIT=$rc" >> finn_perchannel_a7/pool_rewrite_200.log
exit "$rc"
