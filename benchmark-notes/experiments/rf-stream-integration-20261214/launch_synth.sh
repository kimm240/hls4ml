#!/bin/bash
set -u
cd "/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/hls4ml_stream_fix_synth"
prior="/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/hls4ml_integration_synth"
echo waiting_prior_synthesis >status.txt
while true;do
 state=$(cat "$prior/status.txt" 2>/dev/null || true)
 case "$state" in synthesis_completed|synthesis_failed|missing_report)break;; esac
 if ! ps -p 235888 -o args= | grep -Fq "$prior/launch_synth.sh";then echo prior_process_missing >status.txt;exit 1;fi
 sleep 30
done
while true;do a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);s=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo);d=$(df -Pk . | awk 'NR==2 {print $4}');if [ "$a" -ge 39845888 ] && [ "$s" -ge 524288 ] && [ "$d" -ge 52428800 ];then break;fi;echo waiting_resources >status.txt;sleep 30;done
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 20971520
ulimit -s unlimited
export OMP_NUM_THREADS=1
echo synthesis_running >status.txt
date -u +%FT%TZ >start_utc.txt
/usr/bin/time -p -o synth_time.txt nice -n 15 vitis_hls -f build_prj.tcl >synth.log 2>&1
rc=$?;echo "$rc" >exit.txt
if [ "$rc" -ne 0 ];then echo synthesis_failed >status.txt;exit "$rc";fi
find rf_square_prj -iname '*csynth.rpt' -type f >reports.txt
if [ ! -s reports.txt ];then echo missing_report >status.txt;exit 1;fi
echo synthesis_completed >status.txt
date -u +%FT%TZ >finish_utc.txt
