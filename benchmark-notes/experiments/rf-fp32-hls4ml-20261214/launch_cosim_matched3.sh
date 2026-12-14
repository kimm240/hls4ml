#!/bin/bash
set -u
cd "/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/hls4ml_integration_synth"
tb="/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/hls4ml_tb_matched3_checked_20261214/rf_square_test.cpp"
echo waiting_synthesis >cosim_status_v3.txt
while true;do
 state=$(cat status.txt 2>/dev/null || true)
 case "$state" in
  synthesis_completed)break;;
  synthesis_failed|missing_report)echo "upstream_$state" >cosim_status_v3.txt;exit 1;;
 esac
 if ! ps -p 235888 -o args= | grep -Fq "$PWD/launch_synth.sh";then echo upstream_process_missing >cosim_status_v3.txt;exit 1;fi
 sleep 30
done
if [ ! -d rf_square_prj/solution1/syn ];then echo missing_synthesis >cosim_status_v3.txt;exit 1;fi
while true;do a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);s=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo);d=$(df -Pk . | awk 'NR==2 {print $4}');if [ "$a" -ge 37748736 ] && [ "$s" -ge 524288 ] && [ "$d" -ge 52428800 ];then break;fi;echo waiting_resources >cosim_status_v3.txt;sleep 30;done
cp rf_square_test.cpp rf_square_test.original.cpp
cp build_opt.tcl build_opt.synth.tcl
cp "$tb" rf_square_test.cpp
sha256sum rf_square_test.cpp >cosim_testbench.sha256
cat >build_opt.tcl <<'EOF'
array set opt {
 reset 0
 csim 0
 synth 0
 cosim 1
 validation 0
 export 0
 vsynth 0
 fifo_opt 0
 pnr 0
}
EOF
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 20971520
ulimit -s unlimited
export OMP_NUM_THREADS=1
echo cosim_running >cosim_status_v3.txt
date -u +%FT%TZ >cosim_start_utc.txt
/usr/bin/time -p -o cosim_time.txt nice -n 15 vitis_hls -f build_prj.tcl >cosim.log 2>&1
rc=$?;echo "$rc" >cosim_exit.txt
if [ "$rc" -ne 0 ];then echo cosim_failed >cosim_status_v3.txt;exit "$rc";fi
if ! grep -q 'TEST_PASS samples=3 scores=33' cosim.log;then echo missing_test_marker >cosim_status_v3.txt;exit 1;fi
report=rf_square_prj/solution1/sim/report/rf_square_cosim.rpt
if [ ! -f "$report" ] || ! grep -F "Verilog" "$report" | grep -Fq "Pass";then echo missing_cosim_pass >cosim_status_v3.txt;exit 1;fi
echo cosim_passed >cosim_status_v3.txt
date -u +%FT%TZ >cosim_finish_utc.txt
