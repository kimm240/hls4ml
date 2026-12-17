#!/bin/bash
set -u
p="/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_verilator_fifo_backpressure_probe_20261217"
build="/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_verilator5_build_probe_20261214"
io="/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_verilator_io_preparation2_20261214"
suite=/home/user/ai-toolchain-benchmark-20261208/engines/oss-cad-suite-20261213/oss-cad-suite
vlib=/tools/Xilinx/Vitis/2024.2/lnx64/tools/fpo_v7_1
if [ "$(cat "$(dirname "$p")/realcal_verilator5_smoke_events_20261214/status.txt")" != passed ]; then echo event_smoke_not_passed >"$p/status.txt";exit 1;fi
ulimit -v 14680064
ulimit -s unlimited
obj="$build/obj_dir"
echo link_running >"$p/status.txt"
g++ -std=c++17 -O1 -fcoroutines -I"$obj" -I"$suite/share/verilator/include" -I"$suite/share/verilator/include/vltstd" -c "$p/driver.cpp" -o "$p/driver.o" >"$p/link.log" 2>&1 || { echo driver_compile_failed >"$p/status.txt";exit 1; }
/usr/bin/time -p -o "$p/link_time.txt" g++ "$p/driver.o" "$obj/cmodel.o" "$obj"/verilated*.o "$obj/Vlint_top__ALL.a" -L"$vlib" -Wl,-rpath,"$vlib" -lIp_floating_point_v7_1_bitacc_cmodel -pthread -latomic -o "$p/infer" >>"$p/link.log" 2>&1 || { echo link_failed >"$p/status.txt";exit 1; }
export LD_LIBRARY_PATH="$vlib:/tools/Xilinx/Vivado/2024.2/lib/lnx64.o:${LD_LIBRARY_PATH:-}"
cd "$build" || exit 1
python3 "/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_verilator_memory_manifest2_20261214/verify.py" >"$p/memory_before.json" 2>&1 || { echo memory_before_failed >"$p/status.txt";exit 1; }
echo inference_running >"$p/status.txt"
/usr/bin/time -p -o "$p/inference_time.txt" nice -n 15 "$p/infer" "$io/input_words.hex" "$p/output_words.hex" 1000 5000000000 >"$p/infer.log" 2>&1
rc=$?
if [ "$rc" -ne 0 ]; then echo "diagnostic_exit_$rc" >"$p/status.txt"; exit "$rc"; fi
if grep -q '^CYCLE_SAMPLE start=10000000 end_exclusive=11000000 ' "$p/infer.log"; then echo diagnostic_completed >"$p/status.txt"; else echo diagnostic_missing_sample >"$p/status.txt"; exit 1; fi
exit 0
