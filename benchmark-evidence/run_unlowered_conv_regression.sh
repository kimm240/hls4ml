#!/bin/bash
root=/home/user/ai-toolchain-benchmark-20261208
repo="$root/upstream/hls4ml-worktrees/unlowered-conv-guard"
cd "$repo" || exit 1
export PYTHONPATH="$repo:$root/finn/.venv/lib/python3.12/site-packages:${PYTHONPATH:-}"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
/usr/bin/time -p "$root/hls4ml-isolated-py312/bin/python" -m pytest -q test/pytest/test_unlowered_conv_writer.py test/pytest/test_onnx_activation.py test/pytest/test_multiout_onnx.py > "$root/hls4ml_unlowered_extended_tests.log" 2>&1
rc=$?
echo "EXIT=$rc" >> "$root/hls4ml_unlowered_extended_tests.log"
exit "$rc"
