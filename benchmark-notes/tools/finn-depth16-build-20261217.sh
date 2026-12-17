#!/bin/bash
cd "/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_verilator_fifo_depth16_candidate_20261217" || exit 1
suite=/home/user/ai-toolchain-benchmark-20261208/engines/oss-cad-suite-20261213/oss-cad-suite
echo waiting_resources >status.txt
while true;do a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);s=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo);if [ "$a" -ge 36700160 ] && [ "$s" -ge 524288 ];then break;fi;sleep 30;done
ulimit -v 14680064
ulimit -s unlimited
echo build_running >status.txt
/usr/bin/time -p -o build_time.txt nice -n 15 "$suite/bin/verilator" --cc --exe --build --timing -j 2 --output-split 10000 -Wno-fatal -Wno-USEBEFOREDECL --top-module lint_top -y local_unisims -y /tools/Xilinx/Vivado/2024.2/data/verilog/src/unisims -f sources.f float_surrogate.sv lint_top.sv /tools/Xilinx/Vivado/2024.2/data/verilog/src/glbl.v smoke.cpp cmodel.cpp -CFLAGS "-O1 -I/tools/Xilinx/Vitis/2024.2/include" -LDFLAGS "-L/tools/Xilinx/Vitis/2024.2/lnx64/tools/fpo_v7_1 -Wl,-rpath,/tools/Xilinx/Vitis/2024.2/lnx64/tools/fpo_v7_1 -lIp_floating_point_v7_1_bitacc_cmodel" >build.log 2>&1
rc=$?;echo "$rc" >build_exit.txt
if [ "$rc" -ne 0 ];then echo "build_exit_$rc" >status.txt;exit "$rc";fi
echo smoke_running >status.txt
/usr/bin/time -p -o smoke_time.txt nice -n 15 ./obj_dir/Vlint_top >smoke.log 2>&1
rc=$?;echo "$rc" >smoke_exit.txt
if [ "$rc" -eq 0 ] && grep -q 'SMOKE_PASS' smoke.log;then echo smoke_pass >status.txt;else echo "smoke_exit_$rc" >status.txt;fi
