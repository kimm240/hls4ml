#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1
echo waiting_resources >status.txt
while :; do
 a=$(awk "/^MemAvailable:/ {print \$2}" /proc/meminfo)
 d=$(df -Pk . | awk "NR==2 {print \$4}")
 if [ "$a" -ge 57671680 ] && [ "$d" -ge 52428800 ]; then break; fi
 sleep 60
done
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 50331648
ulimit -s unlimited
export OMP_NUM_THREADS=1
date -u +%FT%TZ >start_utc.txt
echo synthesis_running >status.txt
/usr/bin/time -p -o synth_time.txt nice -n 15 vitis_hls -f build_prj.tcl >synth.log 2>&1
rc=$?
echo "$rc" >exit.txt
if [ "$rc" -ne 0 ]; then echo synthesis_failed >status.txt; exit "$rc"; fi
if [ ! -s rf_square_prj/solution1/syn/report/rf_square_csynth.rpt ]; then echo missing_report >status.txt; exit 1; fi
echo synthesis_completed >status.txt
date -u +%FT%TZ >finish_utc.txt
