#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source /tools/Xilinx/Vitis/2024.2/settings64.sh
root=/home/user/ai-toolchain-benchmark-20261208
for mode in original static; do
 mkdir -p "$mode"
 cp "$mode.cpp" "$mode/design.cpp"
 cp tb.cpp "$mode/tb.cpp"
 cp -a nnet_utils "$mode/nnet_utils"
 cat > "$mode/hls_config.cfg" <<'EOF'
part=xc7z020clg400-1
[hls]
clock=40ns
flow_target=vivado
syn.file=design.cpp
syn.top=transpose_top
tb.file=tb.cpp
EOF
 cd "$mode"
 python3 "$root/timing/timed_stage.py" --run-id "transpose64-$mode" --stage csim --record "$root/timing/transpose64_${mode}_csim.json" --log "$root/timing/transpose64_${mode}_csim.log" -- vitis-run --mode hls --config hls_config.cfg --work_dir transpose_top --csim
 python3 "$root/timing/timed_stage.py" --run-id "transpose64-$mode" --stage csynth --record "$root/timing/transpose64_${mode}_csynth.json" --log "$root/timing/transpose64_${mode}_csynth.log" -- v++ --compile --mode hls --config hls_config.cfg --work_dir transpose_top
 cd ..
done
