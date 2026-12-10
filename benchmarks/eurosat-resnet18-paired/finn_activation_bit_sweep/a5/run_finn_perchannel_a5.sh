#!/bin/bash
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18 || exit 1
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
/usr/bin/time -p /home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python finn_perchannel_a5.py > finn_perchannel_a5.log 2>&1
rc=$?
echo "EXIT=$rc" >> finn_perchannel_a5.log
exit "$rc"
