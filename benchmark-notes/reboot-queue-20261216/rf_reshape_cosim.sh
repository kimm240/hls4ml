#!/bin/bash
set -u
here="$(cd "$(dirname "$0")" && pwd)"
p="/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_rf_input_reshape128_synth_reboot_20261216"
echo waiting_resources >"$here/status.txt"
while :;do
 a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);d=$(df -Pk "$p" | awk 'NR==2 {print $4}')
 [ "$a" -ge 44040192 ] && [ "$d" -ge 52428800 ] && break
 sleep 60
done
cd "$p" || exit 1
printf '%s  %s\n' 5b000c5d8bbd0ef65bd9766e722b2e3caff2ca018699f5eb46e37b5099272f98 tb_data/tb_input_features.dat 86a3c3c0ade028773b050c09301f59d21043ea79132be1b0767303145cb32665 tb_data/tb_output_predictions.dat 85d953d81c85d74b5b2c58f009b422a46f208f607b55db0491c4fd7749cd0470 firmware/rfint.cpp | sha256sum -c >"$here/identity.log" 2>&1 || { echo identity_failed >"$here/status.txt";exit 1; }
for n in tb_input_features.dat tb_output_predictions.dat;do cp "tb_data/$n" "$here/$n.all220" || exit 1;done
cp build_opt.tcl "$here/build_opt.synth.tcl" || exit 1
restore(){ for n in tb_input_features.dat tb_output_predictions.dat;do cp "$here/$n.all220" "tb_data/$n";done;cp "$here/build_opt.synth.tcl" build_opt.tcl; }
trap restore EXIT
for n in tb_input_features.dat tb_output_predictions.dat;do head -n 3 "$here/$n.all220" >"tb_data/$n";done
printf '%s\n' 'array set opt { reset 0 csim 0 synth 0 cosim 1 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }' >build_opt.tcl
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -n 8192 || { echo file_limit_failed >"$here/status.txt";exit 1; }
ulimit -v 33554432;ulimit -s unlimited;export OMP_NUM_THREADS=1
date -u +%FT%TZ >"$here/start_utc.txt";echo cosim_running >"$here/status.txt"
/usr/bin/time -p -o "$here/cosim_time.txt" nice -n 15 vitis_hls -f build_prj.tcl >"$here/cosim.log" 2>&1
r=$?;echo "$r" >"$here/exit.txt"
if [ "$r" -ne 0 ];then echo cosim_failed >"$here/status.txt";exit "$r";fi
report=rfint_prj/solution1/sim/report/rfint_cosim.rpt
if ! grep -q 'C/RTL co-simulation finished: PASS' "$here/cosim.log" || ! grep -F Verilog "$report" | grep -Fq Pass;then echo missing_pass >"$here/status.txt";exit 1;fi
python3 - tb_data/rtl_cosim_results.log "$here/tb_output_predictions.dat.all220" "$here/exact_check.json" <<'PY'
from pathlib import Path
from decimal import Decimal
import json,sys
x=[Decimal(v) for v in Path(sys.argv[1]).read_text().split()];y=[Decimal(v) for v in Path(sys.argv[2]).read_text().split()[:33]]
ok=len(x)==len(y)==33 and all(a==b for a,b in zip(x,y));Path(sys.argv[3]).write_text(json.dumps({'samples':3,'scores':len(x),'exact_match':ok},indent=2)+'\n');raise SystemExit(0 if ok else 1)
PY
if [ $? -ne 0 ];then echo score_mismatch >"$here/status.txt";exit 1;fi
echo cosim_passed >"$here/status.txt";date -u +%FT%TZ >"$here/finish_utc.txt"
