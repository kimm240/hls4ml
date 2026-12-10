#!/bin/bash
source /tools/Xilinx/Vivado/2024.2/settings64.sh
cd /home/user/ai-toolchain-benchmark-20261208/rf/direct_rtl_integer8_20261210 || exit 1
date -u +%FT%TZ > xsim_start_utc.txt
xvlog --sv rf_integer8_rtl.sv tb.sv > xvlog.log 2>&1
rc=$?; echo "EXIT=$rc" >> xvlog.log; test "$rc" -eq 0 || exit "$rc"
xelab tb -s rf_tb_snapshot > xelab.log 2>&1
rc=$?; echo "EXIT=$rc" >> xelab.log; test "$rc" -eq 0 || exit "$rc"
/usr/bin/time -p xsim rf_tb_snapshot -runall > xsim.log 2>&1
rc=$?; echo "EXIT=$rc" >> xsim.log
if [ "$rc" -eq 0 ] && grep -q '^TEST_PASS' xsim.log; then
    date -u +%FT%TZ > xsim_pass_utc.txt
    exit 0
fi
exit 1
