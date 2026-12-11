#!/bin/bash
cd /home/user/ai-toolchain-benchmark-20261208
while ps -p 1962597,1914524 -o args= | grep -q -E '[a]llo-container-rf-run-20261211/queue.sh|[q]uant4_first_relu_boundary_20261212/(launch.sh|run.py)'; do sleep 20; done
while true; do
 a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);s=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo);d=$(df -Pk . | awk 'NR==2 {print $4}')
 if [ "$a" -ge 14680064 ] && [ "$s" -ge 10485760 ] && [ "$d" -ge 62914560 ]; then break; fi
 sleep 30
done
ulimit -v 10485760
ulimit -s unlimited
export FINN_ROOT=$PWD/finn FINN_BUILD_DIR=$PWD/resnet50_comparison/finn/realcal_full_stitch_attempt_20261212/work
export PYTHONPATH=$PWD/finn/src:$PWD/finn/deps/brevitas/src:$PWD/resnet50_comparison/finn/realcal_im2col_hw_20261211/extra
export PATH=/tools/Xilinx/Vitis_HLS/2024.2/bin:/tools/Xilinx/Vitis/2024.2/bin:/tools/Xilinx/Vivado/2024.2/bin:$PATH
export XILINX_VIVADO=/tools/Xilinx/Vivado/2024.2 XILINX_HLS=/tools/Xilinx/Vitis/2024.2 XILINX_VITIS=/tools/Xilinx/Vitis/2024.2 OMP_NUM_THREADS=1
exec nice -n 15 ./hls4ml-isolated-py312/bin/python resnet50_comparison/finn/realcal_full_stitch_attempt_20261212/run.py
