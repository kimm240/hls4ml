#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1
prior=/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_rf_static_integer_cosim3_20261214
echo waiting_prior_rtl_check >status.txt
while :; do
 state=$(cat "$prior/status.txt" 2>/dev/null || true)
 case "$state" in cosim_passed|cosim_failed|cosim_missing_pass|cosim_missing_report|score_mismatch|skipped_integer_synthesis_not_completed) break;; integer_launcher_missing|prior_chain_missing|prior_launcher_missing) echo prior_chain_missing >status.txt; exit 1;; esac
 if ! ps -p 387012 -o args= | grep -Fq "$prior/launch.sh"; then echo prior_launcher_missing >status.txt; exit 1; fi
 sleep 60
done
serial=/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/hls4ml_resource_rf_serial_relu_20261214
echo waiting_serial_synthesis >status.txt
while :; do
 state=$(cat "$serial/status.txt" 2>/dev/null || true)
 case "$state" in synthesis_completed|synthesis_failed|missing_report) break;; prior_chain_missing|prior_process_missing) echo prior_chain_missing >status.txt; exit 1;; esac
 if ! ps -p 384397 -o args= | grep -Fq "$serial/launch.sh"; then echo prior_launcher_missing >status.txt; exit 1; fi
 sleep 60
done
echo waiting_resources >status.txt
while :; do
 a=$(awk "/^MemAvailable:/ {print \$2}" /proc/meminfo)
 d=$(df -Pk . | awk "NR==2 {print \$4}")
 if [ "$a" -ge 44040192 ] && [ "$d" -ge 52428800 ]; then break; fi
 sleep 60
done
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 25165824
ulimit -s unlimited
export OMP_NUM_THREADS=1
echo synthesis_running >status.txt
date -u +%FT%TZ >start_utc.txt
/usr/bin/time -p -o synth_time.txt nice -n 15 vitis_hls -f build_prj.tcl >synth.log 2>&1
rc=$?
echo "$rc" >exit.txt
if [ "$rc" -ne 0 ]; then echo synthesis_failed >status.txt; exit "$rc"; fi
if [ ! -s myproject_prj/solution1/syn/report/myproject_csynth.rpt ]; then echo missing_report >status.txt; exit 1; fi
echo synthesis_completed >status.txt
date -u +%FT%TZ >finish_utc.txt
