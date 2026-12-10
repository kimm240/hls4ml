#!/bin/bash
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/finn_perchannel/mvau4_lutram_trial || exit 1
/usr/bin/time -p vitis_hls -f synth.tcl > synth.log 2>&1
rc=$?
echo "EXIT=$rc" >> synth.log
exit "$rc"
