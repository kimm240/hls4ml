#!/bin/bash
set -u
here="$(cd "$(dirname "$0")" && pwd)"
prj=/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_rf_static_integer_retry_20261214
serial=/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/hls4ml_resource_rf_serial_relu_20261214
echo waiting_integer_synthesis >"$here/status.txt"
while :; do
 state=$(cat "$prj/status.txt" 2>/dev/null || true)
 case "$state" in synthesis_completed) break;; synthesis_failed|missing_report|prior_chain_missing|prior_process_missing) echo skipped_integer_synthesis_not_completed >"$here/status.txt"; exit 1;; esac
 if ! ps -p 384381 -o args= | grep -Fq "$prj/launch.sh"; then echo integer_launcher_missing >"$here/status.txt"; exit 1; fi
 sleep 60
done
echo waiting_serial_relu_synthesis >"$here/status.txt"
while :; do
 state=$(cat "$serial/status.txt" 2>/dev/null || true)
 case "$state" in synthesis_completed|synthesis_failed|missing_report) break;; prior_chain_missing|prior_process_missing) echo prior_chain_missing >"$here/status.txt"; exit 1;; esac
 if ! ps -p 384397 -o args= | grep -Fq "$serial/launch.sh"; then echo prior_launcher_missing >"$here/status.txt"; exit 1; fi
 sleep 60
done
echo waiting_resources >"$here/status.txt"
while :; do
 a=$(awk "/^MemAvailable:/ {print \$2}" /proc/meminfo)
 d=$(df -Pk . | awk "NR==2 {print \$4}")
 if [ "$a" -ge 44040192 ] && [ "$d" -ge 52428800 ]; then break; fi
 sleep 60
done
for name in tb_input_features.dat tb_output_predictions.dat; do
 cp "$prj/tb_data/$name" "$here/$name.all220" || exit 1
 head -n 3 "$here/$name.all220" >"$prj/tb_data/$name"
done
cp "$prj/build_opt.tcl" "$here/build_opt.synth.tcl"
restore() {
 for name in tb_input_features.dat tb_output_predictions.dat; do cp "$here/$name.all220" "$prj/tb_data/$name"; done
 cp "$here/build_opt.synth.tcl" "$prj/build_opt.tcl"
}
trap restore EXIT
printf "%s\n" "array set opt { reset 0 csim 0 synth 0 cosim 1 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }" >"$prj/build_opt.tcl"
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 33554432
ulimit -s unlimited
export OMP_NUM_THREADS=1
cd "$prj" || exit 1
date -u +%FT%TZ >"$here/start_utc.txt"
echo cosim_running >"$here/status.txt"
/usr/bin/time -p -o "$here/cosim_time.txt" nice -n 15 vitis_hls -f build_prj.tcl >"$here/cosim.log" 2>&1
rc=$?
echo "$rc" >"$here/exit.txt"
if [ "$rc" -ne 0 ]; then echo cosim_failed >"$here/status.txt"; exit "$rc"; fi
if ! grep -q "C/RTL co-simulation finished: PASS" "$here/cosim.log"; then echo cosim_missing_pass >"$here/status.txt"; exit 1; fi
if ! test -s "$prj/rfint_prj/solution1/sim/report/rfint_cosim.rpt"; then echo cosim_missing_report >"$here/status.txt"; exit 1; fi
python3 - "$prj/tb_data/rtl_cosim_results.log" "$here/tb_output_predictions.dat.all220" "$here/exact_check.json" <<'PY'
from pathlib import Path
import json,sys
got=[float(x) for x in Path(sys.argv[1]).read_text().split()]
want=[int(x) for x in Path(sys.argv[2]).read_text().split()[:33]]
passed=len(got)==len(want)==33 and all(a==b for a,b in zip(got,want))
Path(sys.argv[3]).write_text(json.dumps({"samples":3,"expected_scores":33,"actual_scores":len(got),"exact_match":passed},indent=2)+"\n")
raise SystemExit(0 if passed else 1)
PY
rc=$?
if [ "$rc" -ne 0 ]; then echo score_mismatch >"$here/status.txt"; exit "$rc"; fi
echo cosim_passed >"$here/status.txt"
date -u +%FT%TZ >"$here/finish_utc.txt"
