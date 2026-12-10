#!/bin/bash
cd /home/user/ai-toolchain-benchmark-20261208/upstream/hls4ml-worktrees/names || exit 1
export PYTHONPATH=/home/user/ai-toolchain-benchmark-20261208/finn/.venv/lib/python3.12/site-packages:${PYTHONPATH:-}
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
/usr/bin/time -p /home/user/ai-toolchain-benchmark-20261208/hls4ml-isolated-py312/bin/python -m pytest -q test/pytest/test_multiout_onnx.py > /home/user/ai-toolchain-benchmark-20261208/hls4ml_multiout_regression.log 2>&1
rc=$?
echo "EXIT=$rc" >> /home/user/ai-toolchain-benchmark-20261208/hls4ml_multiout_regression.log
exit "$rc"
