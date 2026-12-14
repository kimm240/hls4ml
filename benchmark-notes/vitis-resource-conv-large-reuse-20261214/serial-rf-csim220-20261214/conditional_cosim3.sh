#!/bin/bash
set -u
here="$(cd "$(dirname "$0")" && pwd)"
prj=/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/hls4ml_resource_rf_serial_relu_20261214
yolo=/home/user/ai-toolchain-benchmark-20261208/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_retry_20261214
echo waiting_serial_synthesis >"$here/status.txt"
while :; do
 state=$(cat "$prj/status.txt" 2>/dev/null || true)
 case "$state" in synthesis_completed) break;; synthesis_failed|missing_report|prior_chain_missing|prior_process_missing) echo skipped_serial_synthesis_not_completed >"$here/status.txt"; exit 1;; esac
 if ! ps -p 384397 -o args= | grep -Fq "$prj/launch.sh"; then echo serial_launcher_missing >"$here/status.txt"; exit 1; fi
 sleep 60
done
echo waiting_yolo_synthesis >"$here/status.txt"
while :; do
 state=$(cat "$yolo/status.txt" 2>/dev/null || true)
 case "$state" in synthesis_completed|synthesis_failed|missing_report) break;; prior_chain_missing|prior_launcher_missing) echo yolo_chain_missing >"$here/status.txt"; exit 1;; esac
 if ! ps -p 396786 -o args= | grep -Fq "$yolo/launch.sh"; then echo yolo_launcher_missing >"$here/status.txt"; exit 1; fi
 sleep 60
done
echo waiting_resources >"$here/status.txt"
while :; do
 a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo); d=$(df -Pk "$prj" | awk 'NR==2 {print $4}')
 if [ "$a" -ge 44040192 ] && [ "$d" -ge 52428800 ]; then break; fi
 sleep 60
done
python3 - "$prj" <<'PY' || { echo fixture_identity_failed >"$here/status.txt"; exit 1; }
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]); r=json.loads((p/'fixture_identity.json').read_text())
for f,key in [('tb_data/tb_input_features.dat','input_text_sha256'),('tb_data/tb_output_predictions.dat','expected_text_sha256')]:
 q=p/f; assert hashlib.sha256(q.read_bytes()).hexdigest()==r[key] and len(q.read_text().splitlines())==220
assert not (p/'tb_data/rtl_cosim_results.log').exists()
PY
for name in tb_input_features.dat tb_output_predictions.dat; do cp "$prj/tb_data/$name" "$here/$name.all220" || exit 1; done
cp "$prj/build_opt.tcl" "$here/build_opt.synth.tcl" || exit 1
restore() { for name in tb_input_features.dat tb_output_predictions.dat; do cp "$here/$name.all220" "$prj/tb_data/$name"; done; cp "$here/build_opt.synth.tcl" "$prj/build_opt.tcl"; }
trap restore EXIT
for name in tb_input_features.dat tb_output_predictions.dat; do head -n 3 "$here/$name.all220" >"$prj/tb_data/$name" || exit 1; done
printf '%s\n' 'array set opt { reset 0 csim 0 synth 0 cosim 1 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }' >"$prj/build_opt.tcl"
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -n 8192 || { echo file_limit_failed >"$here/status.txt"; exit 1; }
ulimit -v 33554432
ulimit -s unlimited
export OMP_NUM_THREADS=1
cd "$prj" || exit 1
date -u +%FT%TZ >"$here/start_utc.txt"
echo cosim_running >"$here/status.txt"
/usr/bin/time -p -o "$here/time.txt" nice -n 15 vitis_hls -f build_prj.tcl >"$here/cosim.log" 2>&1
rc=$?; echo "$rc" >"$here/exit.txt"
if [ "$rc" -ne 0 ]; then echo cosim_failed >"$here/status.txt"; exit "$rc"; fi
if ! grep -q 'C/RTL co-simulation finished: PASS' "$here/cosim.log"; then echo missing_pass >"$here/status.txt"; exit 1; fi
if [ ! -s "$prj/rf_square_prj/solution1/sim/report/rf_square_cosim.rpt" ]; then echo missing_report >"$here/status.txt"; exit 1; fi
python3 - "$prj/tb_data/rtl_cosim_results.log" "$here/tb_output_predictions.dat.all220" "$here/check.json" <<'PY'
import json,math,sys
from pathlib import Path
got=[float(x) for x in Path(sys.argv[1]).read_text().split()]; want=[float(x) for x in Path(sys.argv[2]).read_text().split()[:33]]
assert len(got)==len(want)==33 and all(math.isfinite(x) for x in got)
d=[abs(a-b) for a,b in zip(got,want)]; r={'samples':3,'scores':33,'tolerance':1e-4,'max_abs_error':max(d),'within_tolerance':sum(x<=1e-4 for x in d),'passed':all(x<=1e-4 for x in d),'scope':'three-input FP32 model RTL cosimulation, not board inference'}
Path(sys.argv[3]).write_text(json.dumps(r,indent=2)+'\n'); raise SystemExit(0 if r['passed'] else 1)
PY
rc=$?; if [ "$rc" -ne 0 ]; then echo score_mismatch >"$here/status.txt"; exit "$rc"; fi
echo cosim_passed >"$here/status.txt"; date -u +%FT%TZ >"$here/finish_utc.txt"
