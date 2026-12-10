#!/bin/bash
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18 || exit 1
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
/usr/bin/time -p /home/user/ai-toolchain-benchmark-20261208/hls4ml-isolated-py312/bin/python hls4ml_patched_original_names/prepare_convert.py > hls4ml_patched_original_names/conversion.log 2>&1
rc=$?
echo "EXIT=$rc" >> hls4ml_patched_original_names/conversion.log
exit "$rc"
