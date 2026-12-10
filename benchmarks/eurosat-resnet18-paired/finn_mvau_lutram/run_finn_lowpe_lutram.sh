#!/bin/bash
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export FINN_BUILD_DIR=/home/user/ai-toolchain-benchmark-20261208/finn_build_eurosat_perchannel_lowpe_lutram
export NUM_DEFAULT_WORKERS=2 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18 || exit 1
/usr/bin/time -p /home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python finn_pool_continue_lowpe_lutram.py > finn_perchannel_continue_lowpe_lutram.log 2>&1
rc=$?
echo "EXIT=$rc" >> finn_perchannel_continue_lowpe_lutram.log
exit "$rc"
