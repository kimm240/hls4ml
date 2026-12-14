#!/bin/bash
set -u
cd /home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/resource_conv_rtl_smoke_20261214
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 8388608
ulimit -s unlimited
export OMP_NUM_THREADS=1
echo csim_running >status.txt
date -u +%FT%TZ >start_utc.txt
/usr/bin/time -p -o csim_time.txt nice -n 15 vitis-run --mode hls --config hls_config.cfg --work_dir conv_top --csim >csim.log 2>&1
rc=$?;echo "$rc" >csim_exit.txt
if [ "$rc" -ne 0 ] || ! grep -q 'TEST_PASS cases=3 scores=24' csim.log;then echo csim_failed >status.txt;exit 1;fi
echo synthesis_running >status.txt
/usr/bin/time -p -o synth_time.txt nice -n 15 v++ --compile --mode hls --config hls_config.cfg --work_dir conv_top >synth.log 2>&1
rc=$?;echo "$rc" >synth_exit.txt
if [ "$rc" -ne 0 ] || [ ! -d conv_top/hls/syn ];then echo synthesis_failed >status.txt;exit 1;fi
# No csim.argv or cosim.argv is used by this testbench.
if grep -Eq '^[[:space:]]*(csim|cosim)\.argv[[:space:]]*=' hls_config.cfg;then echo unexpected_argv >status.txt;exit 1;fi
echo cosim_running >status.txt
/usr/bin/time -p -o cosim_time.txt nice -n 15 vitis-run --mode hls --config hls_config.cfg --work_dir conv_top --cosim >cosim.log 2>&1
rc=$?;echo "$rc" >cosim_exit.txt
if [ "$rc" -ne 0 ] || ! grep -q 'C/RTL co-simulation finished: PASS' cosim.log || ! grep -q 'TEST_PASS cases=3 scores=24' cosim.log;then echo cosim_failed >status.txt;exit 1;fi
echo cosim_passed >status.txt
date -u +%FT%TZ >finish_utc.txt
