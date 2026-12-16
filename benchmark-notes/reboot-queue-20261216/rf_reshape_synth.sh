#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1
echo waiting_resources >status.txt
while :; do
 a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);d=$(df -Pk . | awk 'NR==2 {print $4}')
 [ "$a" -ge 54525952 ] && [ "$d" -ge 52428800 ] && break
 sleep 60
done
printf '%s  %s\n' 85d953d81c85d74b5b2c58f009b422a46f208f607b55db0491c4fd7749cd0470 firmware/rfint.cpp | sha256sum -c >identity.log 2>&1 || { echo identity_failed >status.txt;exit 1; }
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 46137344;ulimit -s unlimited;export OMP_NUM_THREADS=1
date -u +%FT%TZ >start_utc.txt;echo synthesis_running >status.txt
/usr/bin/time -p -o synth_time.txt nice -n 15 vitis_hls -f build_prj.tcl >synth.log 2>&1
r=$?;echo "$r" >exit.txt
if [ "$r" -ne 0 ];then echo synthesis_failed >status.txt;exit "$r";fi
if [ ! -s rfint_prj/solution1/syn/report/rfint_csynth.rpt ];then echo missing_report >status.txt;exit 1;fi
echo synthesis_completed >status.txt;date -u +%FT%TZ >finish_utc.txt
