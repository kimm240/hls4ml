#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18
cd "$root" || exit 1
while kill -0 1416117 2>/dev/null; do sleep 10; done
if ! grep -q '^EXIT=0$' hls4ml_safe_names/conversion.log; then
 echo 'SKIP: conversion failed'; exit 1
fi
calls=$(grep -c 'nnet::.*conv_2d_cl' hls4ml_safe_names/generated/firmware/eurosat_resnet18.cpp)
if [ "$calls" != 20 ]; then
 echo "SKIP: expected 20 convolution calls, got $calls"; exit 1
fi
while kill -0 1407103 2>/dev/null; do sleep 30; done
# Avoid running two large model compilers simultaneously.
while kill -0 1627588 2>/dev/null; do sleep 30; done
while :; do
 available=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
 [ "$available" -ge 33554432 ] && break
 sleep 30
done
work="$root/hls4ml_safe_names/generated"
cp "$root/hls4ml/csim_unlimited_stack/tb_data/tb_input_features.dat" "$work/tb_data/"
cp "$root/hls4ml/csim_unlimited_stack/tb_data/tb_output_predictions.dat" "$work/tb_data/"
cp "$root/hls4ml/generated/build_opt.tcl" "$work/"
cd "$work" || exit 1
set +u
source /tools/Xilinx/Vitis_HLS/2024.2/settings64.sh
set -u
ulimit -s unlimited
/usr/bin/time -p vitis_hls -f build_prj.tcl > ../csim.log 2>&1
rc=$?
echo "EXIT=$rc" >> ../csim.log
if [ "$rc" -ne 0 ]; then exit "$rc"; fi
/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python - <<'PY'
import json
from pathlib import Path
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18')
work=root/'hls4ml_safe_names'
expected=np.load(root/'test_cpu_outputs.npz')['logits'][[0,79,159]]
actual=np.loadtxt(work/'generated/tb_data/csim_results.log').reshape(-1,10)
assert actual.shape==expected.shape==(3,10) and np.isfinite(actual).all()
result={'status':'compared','scope':'safe-name hls4ml C simulation vs float CPU; 3 held-out images','indices':[0,79,159],'top1_equal':(actual.argmax(1)==expected.argmax(1)).tolist(),'hls_top1':actual.argmax(1).tolist(),'cpu_top1':expected.argmax(1).tolist(),'max_abs_error':float(np.max(np.abs(actual-expected))),'mean_abs_error':float(np.mean(np.abs(actual-expected)))}
(work/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
PY
