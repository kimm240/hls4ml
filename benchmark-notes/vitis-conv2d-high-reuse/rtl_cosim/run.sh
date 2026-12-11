#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source /tools/Xilinx/Vitis/2024.2/settings64.sh
ulimit -s unlimited
root=/home/user/ai-toolchain-benchmark-20261208
timer="$root/timing/timed_stage.py"
python3 "$timer" --run-id conv2d-reuse12-rtl --stage csim --record "$root/timing/conv2d_reuse12_rtl_csim.json" --log "$root/timing/conv2d_reuse12_rtl_csim.log" -- vitis-run --mode hls --config hls_config.cfg --work_dir conv_test --csim
python3 "$timer" --run-id conv2d-reuse12-rtl --stage csynth --record "$root/timing/conv2d_reuse12_rtl_csynth.json" --log "$root/timing/conv2d_reuse12_rtl_csynth.log" -- v++ --compile --mode hls --config hls_config.cfg --work_dir conv_test
test -d conv_test/hls/syn
python3 "$timer" --run-id conv2d-reuse12-rtl --stage cosim --record "$root/timing/conv2d_reuse12_rtl_cosim.json" --log "$root/timing/conv2d_reuse12_rtl_cosim.log" -- vitis-run --mode hls --config hls_config.cfg --work_dir conv_test --cosim
