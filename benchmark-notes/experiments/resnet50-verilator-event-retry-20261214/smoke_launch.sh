#!/bin/bash
set -u
p="$(cd "$(dirname "$0")" && pwd)";b="$(dirname "$p")/realcal_verilator5_build_probe_20261214";obj="$b/obj_dir";suite=/home/user/ai-toolchain-benchmark-20261208/engines/oss-cad-suite-20261213/oss-cad-suite;vlib=/tools/Xilinx/Vitis/2024.2/lnx64/tools/fpo_v7_1
ulimit -v 14680064;ulimit -s unlimited
export LD_LIBRARY_PATH="$vlib:/tools/Xilinx/Vivado/2024.2/lib/lnx64.o:${LD_LIBRARY_PATH:-}"
echo compiling >"$p/status.txt";date -u +%FT%TZ >"$p/start_utc.txt"
g++ -std=c++17 -O1 -fcoroutines -I"$obj" -I"$suite/share/verilator/include" -I"$suite/share/verilator/include/vltstd" -c "$p/smoke.cpp" -o "$p/smoke.o" >"$p/link.log" 2>&1 || { echo compile_failed >"$p/status.txt";exit 1; }
/usr/bin/time -p -o "$p/link_time.txt" g++ "$p/smoke.o" "$obj/cmodel.o" "$obj"/verilated*.o "$obj/Vlint_top__ALL.a" -L"$vlib" -Wl,-rpath,"$vlib" -lIp_floating_point_v7_1_bitacc_cmodel -pthread -latomic -o "$p/smoke" >>"$p/link.log" 2>&1 || { echo link_failed >"$p/status.txt";exit 1; }
cd "$b" || exit 1;echo running >"$p/status.txt"
/usr/bin/time -p -o "$p/run_time.txt" nice -n 15 "$p/smoke" >"$p/smoke.log" 2>&1
rc=$?;echo "$rc" >"$p/exit.txt"
if [ "$rc" -eq 0 ] && grep -q 'SMOKE_PASS' "$p/smoke.log";then echo passed >"$p/status.txt";else echo failed >"$p/status.txt";fi
date -u +%FT%TZ >"$p/finish_utc.txt"
