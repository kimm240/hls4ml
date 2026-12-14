#!/bin/bash
set -u
here="$(cd "$(dirname "$0")" && pwd)"; base="$(dirname "$here")"; p="$base/cap64_scalar_zcu104_retry_20261214"; lib="$base/cap64_lut8192_scalar_zcu104_20261211/firmware/myproject-5116c572.so"
ulimit -v 8388608; ulimit -s unlimited; export OMP_NUM_THREADS=1
echo compiling >"$here/status.txt"; date -u +%FT%TZ >"$here/start_utc.txt"
/usr/bin/time -p -o "$here/compile_time.txt" nice -n 15 g++ -O3 -std=c++23 -fno-gnu-unique -I"$p/firmware/ap_types" "$p/myproject_test.cpp" "$lib" -Wl,-rpath,"$(dirname "$lib")" -o "$here/testbench" >"$here/compile.log" 2>&1
rc=$?; if [ "$rc" -ne 0 ]; then echo compile_failed >"$here/status.txt"; echo "$rc" >"$here/exit.txt"; exit "$rc"; fi
cd "$here" || exit 1; echo running >status.txt
/usr/bin/time -p -o run_time.txt nice -n 15 ./testbench >run.log 2>&1
rc=$?;echo "$rc" >exit.txt
if [ "$rc" -eq 0 ]; then echo tool_completed_needs_score_check >status.txt; else echo run_failed >status.txt; fi
date -u +%FT%TZ >finish_utc.txt
