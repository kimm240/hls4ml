#!/bin/bash
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export FINN_BUILD_DIR=/home/user/ai-toolchain-benchmark-20261208/finn_build_eurosat_recovery_check
export NUM_DEFAULT_WORKERS=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18 || exit 1
/usr/bin/time -p /home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python finn_recovery_hw_check.py > finn_perchannel/recovery_check/conversion.log 2>&1
rc=$?
echo "EXIT=$rc" >> finn_perchannel/recovery_check/conversion.log
exit "$rc"
