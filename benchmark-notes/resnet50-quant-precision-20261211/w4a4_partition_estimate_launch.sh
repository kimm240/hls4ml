#!/bin/bash
set -u
cd /home/user/ai-toolchain-benchmark-20261208
ulimit -v 6291456
ulimit -s unlimited
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export FINN_BUILD_DIR=/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/quant4_gap_partition_estimate_20261211/work
export PYTHONPATH=/home/user/ai-toolchain-benchmark-20261208/finn-multithreshold-bias-worktree/src:/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/quant4_coco32cal_20261211/deps:/home/user/ai-toolchain-benchmark-20261208/finn/deps/brevitas/src:/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_im2col_hw_20261211/extra
export OMP_NUM_THREADS=1
while kill -0 1479841 2>/dev/null || kill -0 1511358 2>/dev/null; do sleep 20; done
if ! python3 -c 'import json;d=json.load(open("resnet50_comparison/finn/quant4_reducemean_gap_retry_20261211/result.json"));assert d.get("hardware_conversion",{}).get("status")=="completed"'; then
 printf '%s\n' 'Upstream conversion did not succeed; no estimate attempted.' > resnet50_comparison/finn/quant4_gap_partition_estimate_20261211/skipped.txt
 exit 1
fi
while true; do
 available=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
 swap=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo)
 if [ "$available" -ge 12582912 ] && [ "$swap" -ge 10485760 ]; then break; fi
 sleep 20
done
exec nice -n 15 ./hls4ml-isolated-py312/bin/python resnet50_comparison/finn/quant4_gap_partition_estimate_20261211/run.py
