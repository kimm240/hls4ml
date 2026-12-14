#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 8388608
ulimit -s unlimited
export OMP_NUM_THREADS=1
echo running >status.txt
date -u +%FT%TZ >start_utc.txt
/usr/bin/time -p -o time.txt nice -n 15 vitis_hls -f build_prj.tcl >csim.log 2>&1
rc=$?; echo "$rc" >exit.txt
if [ "$rc" -eq 0 ]; then echo tool_completed_needs_score_check >status.txt; else echo tool_failed >status.txt; fi
date -u +%FT%TZ >finish_utc.txt
