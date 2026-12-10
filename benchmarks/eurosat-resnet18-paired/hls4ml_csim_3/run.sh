#!/bin/bash
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
ulimit -s unlimited
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/hls4ml/csim_unlimited_stack || exit 1
/usr/bin/time -p ../generated/eurosat_resnet18_prj/solution1/csim/build/csim.exe > run.log 2>&1
rc=$?
echo "EXIT=$rc" >> run.log
exit "$rc"
