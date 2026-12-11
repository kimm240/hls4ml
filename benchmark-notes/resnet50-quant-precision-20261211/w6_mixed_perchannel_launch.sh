#!/bin/bash
set -u
cd /home/user/ai-toolchain-benchmark-20261208
ulimit -v 6291456
ulimit -s unlimited
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export PYTHONPATH=/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/quant4_coco32cal_20261211/deps:/home/user/ai-toolchain-benchmark-20261208/finn/deps/brevitas/src:/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_im2col_hw_20261211/extra
while kill -0 1513282 2>/dev/null; do sleep 20; done
while true; do
 available=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
 swap=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo)
 if [ "$available" -ge 12582912 ] && [ "$swap" -ge 10485760 ]; then break; fi
 sleep 20
done
exec nice -n 15 ./hls4ml-isolated-py312/bin/python resnet50_comparison/finn/quant6mixedpc_coco32cal_20261211/run.py
