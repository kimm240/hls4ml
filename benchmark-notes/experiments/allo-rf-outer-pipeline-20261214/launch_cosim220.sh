#!/bin/bash
set -u
cd "/home/user/ai-toolchain-benchmark-20261208/engines/allo-rf-squarepool-outerpipeoff-cosim220-20261214"
echo prepare >status.txt
/home/user/ai-toolchain-benchmark-20261208/hls4ml-isolated-py312/bin/python prepare.py >prepare.log 2>&1 || { echo prepare_failed >status.txt;exit 1; }
while true;do
 a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);s=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo);d=$(df -Pk . | awk 'NR==2 {print $4}')
 if [ "$a" -ge 41943040 ] && [ "$s" -ge 524288 ] && [ "$d" -ge 52428800 ];then break;fi
 echo waiting_resources >status.txt;sleep 30
done
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 16777216
ulimit -s unlimited
export OMP_NUM_THREADS=1
echo csim_running >status.txt
date -u +%FT%TZ >csim_start_utc.txt
/usr/bin/time -p -o csim_time.txt nice -n 15 vitis-run --mode hls --config "$PWD/hls_config.cfg" --work_dir forward --csim >csim.log 2>&1
rc=$?;echo "$rc" >csim_exit.txt
if [ "$rc" -ne 0 ] || ! grep -q 'TEST_PASS samples=220 scores=2420' csim.log;then echo csim_failed >status.txt;exit 1;fi
echo synthesis_running >status.txt
date -u +%FT%TZ >synth_start_utc.txt
/usr/bin/time -p -o synth_time.txt nice -n 15 v++ --compile --mode hls --config "$PWD/hls_config.cfg" --work_dir forward >synth.log 2>&1
rc=$?;echo "$rc" >synth_exit.txt
if [ "$rc" -ne 0 ];then echo synthesis_failed >status.txt;exit "$rc";fi
if [ ! -d forward/hls/syn ];then echo missing_synthesis >status.txt;exit 1;fi
cosim_arg=$(sed -n 's/^[[:space:]]*cosim.argv[[:space:]]*=[[:space:]]*//p' hls_config.cfg | tail -1)
csim_arg=$(sed -n 's/^[[:space:]]*csim.argv[[:space:]]*=[[:space:]]*//p' hls_config.cfg | tail -1)
if [ -z "$cosim_arg" ] && [ -n "$csim_arg" ];then printf '\ncosim.argv=%s\n' "$csim_arg" >>hls_config.cfg;fi
while true;do a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);s=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo);if [ "$a" -ge 41943040 ] && [ "$s" -ge 524288 ];then break;fi;echo waiting_cosim_resources >status.txt;sleep 30;done
echo cosim_running >status.txt
date -u +%FT%TZ >cosim_start_utc.txt
/usr/bin/time -p -o cosim_time.txt nice -n 15 vitis-run --mode hls --config "$PWD/hls_config.cfg" --work_dir forward --cosim >cosim.log 2>&1
rc=$?;echo "$rc" >cosim_exit.txt
if [ "$rc" -ne 0 ] || ! grep -q 'C/RTL co-simulation finished: PASS' cosim.log || ! grep -q 'TEST_PASS samples=220 scores=2420' cosim.log;then echo cosim_failed >status.txt;exit 1;fi
echo cosim_passed >status.txt
date -u +%FT%TZ >finish_utc.txt
