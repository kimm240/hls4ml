#!/bin/bash
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export PYTHONPATH=/home/user/ai-toolchain-benchmark-20261208/finn-im2col-worktree/src:${PYTHONPATH:-}
export FINN_BUILD_DIR=/home/user/ai-toolchain-benchmark-20261208/finn_build_eurosat_perchannel_a7_pool
export NUM_DEFAULT_WORKERS=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18 || exit 1
/usr/bin/time -p /home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python finn_pool_rewrite_hw_attempt_perchannel_a7.py > finn_perchannel_a7_pool_hw_retry.log 2>&1
rc=$?
echo "EXIT=$rc" >> finn_perchannel_a7_pool_hw_retry.log
exit "$rc"
