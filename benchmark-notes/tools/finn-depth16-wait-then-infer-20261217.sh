#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208
p="$root/resnet50_comparison/finn/realcal_verilator_fifo_depth16_candidate_20261217"
io="$root/resnet50_comparison/finn/realcal_verilator_io_preparation2_20261214"
suite="$root/engines/oss-cad-suite-20261213/oss-cad-suite"
vlib=/tools/Xilinx/Vitis/2024.2/lnx64/tools/fpo_v7_1
pid=16230
start=2810194
status="$p/inference_status.txt"
echo waiting_for_build > "$status"
while [ -r "/proc/$pid/stat" ] && [ "$(awk '{print $22}' "/proc/$pid/stat" 2>/dev/null)" = "$start" ]; do sleep 30; done
if [ "$(cat "$p/status.txt" 2>/dev/null)" != smoke_pass ]; then echo build_or_smoke_not_passed > "$status"; exit 1; fi
python3 "$p/verify_candidate.py" > "$p/verify_candidate.log" 2>&1 || { echo candidate_verification_failed > "$status"; exit 1; }
python3 "$p/verify_generated_memory.py" > "$p/generated_memory_before.json" 2>&1 || { echo generated_memory_verification_failed > "$status"; exit 1; }
ulimit -v 14680064
ulimit -s unlimited
obj="$p/obj_dir"
echo link_running > "$status"
g++ -std=c++17 -O1 -fcoroutines -I"$obj" -I"$suite/share/verilator/include" -I"$suite/share/verilator/include/vltstd" -c "$p/infer_driver.cpp" -o "$p/infer_driver.o" > "$p/infer_link.log" 2>&1 || { echo driver_compile_failed > "$status"; exit 1; }
g++ "$p/infer_driver.o" "$obj/cmodel.o" "$obj"/verilated*.o "$obj/Vlint_top__ALL.a" -L"$vlib" -Wl,-rpath,"$vlib" -lIp_floating_point_v7_1_bitacc_cmodel -pthread -latomic -o "$p/infer" >> "$p/infer_link.log" 2>&1 || { echo link_failed > "$status"; exit 1; }
export LD_LIBRARY_PATH="$vlib:/tools/Xilinx/Vivado/2024.2/lib/lnx64.o:${LD_LIBRARY_PATH:-}"
cd "$p" || exit 1
echo inference_running > "$status"
/usr/bin/time -p -o "$p/inference_time.txt" nice -n 15 "$p/infer" "$io/input_words.hex" "$p/output_words.hex" 1000 2000000 > "$p/infer.log" 2>&1
rc=$?
python3 "$p/verify_generated_memory.py" > "$p/generated_memory_after.json" 2>&1 || { echo generated_memory_after_failed > "$status"; exit 1; }
if [ "$rc" -ne 0 ]; then echo "inference_exit_$rc" > "$status"; exit "$rc"; fi
if ! grep -q '^DRIVER_PASS ' "$p/infer.log"; then echo missing_driver_pass > "$status"; exit 1; fi
echo compare_running > "$status"
cd "$root" || exit 1
export FINN_ROOT="$root/finn" FINN_BUILD_DIR="$io/work" OMP_NUM_THREADS=1
export PYTHONPATH="$root/finn/src:$root/finn/deps/brevitas/src:$root/resnet50_comparison/finn/realcal_im2col_hw_20261211/extra"
export XILINX_VIVADO=/tools/Xilinx/Vivado/2024.2 XILINX_HLS=/tools/Xilinx/Vitis/2024.2 XILINX_VITIS=/tools/Xilinx/Vitis/2024.2
./hls4ml-isolated-py312/bin/python "$io/compare.py" "$p/output_words.hex" "$p/comparison.json" > "$p/compare.log" 2>&1 || { echo compare_failed > "$status"; exit 1; }
python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["state"])' "$p/comparison.json" > "$status"
