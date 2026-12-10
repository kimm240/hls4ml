#!/bin/bash
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export PYTHONPATH=/home/user/ai-toolchain-benchmark-20261208/finn-im2col-worktree/src:${PYTHONPATH:-}
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18 || exit 1
/usr/bin/time -p /home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python finn_perchannel_a7/diagnose_matmul10_intermediates.py > finn_perchannel_a7/disagreement_matmul10_intermediates.log 2>&1
rc=$?
echo "EXIT=$rc" >> finn_perchannel_a7/disagreement_matmul10_intermediates.log
exit "$rc"
