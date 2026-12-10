#!/bin/bash
source /tools/Xilinx/Vitis/2024.2/settings64.sh
cd /home/user/ai-toolchain-benchmark-20261208/rf/direct_integer8_finn_matched_20261210 || exit 1
ulimit -s unlimited
for stage in csim synth cosim; do
  date -u +%FT%TZ > "${stage}_start_utc.txt"
  case "$stage" in
    csim) /usr/bin/time -p vitis-run --mode hls --config rf_integer8.cfg --work_dir rf_integer8 --csim ;;
    synth) /usr/bin/time -p v++ --compile --mode hls --config rf_integer8.cfg --work_dir rf_integer8 ;;
    cosim) test -d rf_integer8/hls/syn || exit 99
           /usr/bin/time -p vitis-run --mode hls --config rf_integer8.cfg --work_dir rf_integer8 --cosim ;;
  esac > "${stage}.log" 2>&1
  rc=$?
  echo "EXIT=$rc" >> "${stage}.log"
  date -u +%FT%TZ > "${stage}_end_utc.txt"
  if [ "$rc" -ne 0 ]; then exit "$rc"; fi
done
