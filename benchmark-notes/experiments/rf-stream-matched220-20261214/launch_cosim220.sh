#!/bin/bash
set -u
here="$(cd "$(dirname "$0")" && pwd)"
base="$(dirname "$here")"
original="$base/hls4ml_stream_fix_synth"
serial="$base/hls4ml_serial_relu_cosim3_20261214"
small=/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube/hls4ml_serial_cosim1_20261214
yolo=/home/user/ai-toolchain-benchmark-20261208/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_retry_20261214
clone="$here/isolated_project"
echo waiting_smallcloud_cosimulation >"$here/cosim220_status.txt"
while :; do
 state=$(cat "$small/status.txt" 2>/dev/null || true)
 case "$state" in cosim_passed|cosim_failed|missing_pass|missing_report|score_mismatch|skipped_smallcloud_synthesis_not_completed|fixture_identity_failed|file_limit_failed) break;; prior_chain_missing|smallcloud_launcher_missing|serial_cosim_launcher_missing|yolo_launcher_missing) echo prior_chain_missing >"$here/cosim220_status.txt";exit 1;; esac
 if ! ps -p 401360 -o args= | grep -Fq 'hls4ml_serial_cosim1_20261214/launch.sh'; then echo smallcloud_launcher_missing >"$here/cosim220_status.txt";exit 1;fi
 sleep 60
done
echo waiting_serial_cosimulation >"$here/cosim220_status.txt"
while :; do
 state=$(cat "$serial/status.txt" 2>/dev/null || true)
 case "$state" in cosim_passed|cosim_failed|missing_pass|missing_report|score_mismatch|skipped_serial_synthesis_not_completed|fixture_identity_failed|file_limit_failed) break;; serial_launcher_missing|yolo_chain_missing|yolo_launcher_missing) echo prior_chain_missing >"$here/cosim220_status.txt";exit 1;; esac
 if ! ps -p 400262 -o args= | grep -Fq 'hls4ml_serial_relu_cosim3_20261214/launch.sh';then echo serial_launcher_missing >"$here/cosim220_status.txt";exit 1;fi
 sleep 60
done
echo waiting_yolo_synthesis >"$here/cosim220_status.txt"
while :; do
 state=$(cat "$yolo/status.txt" 2>/dev/null || true)
 case "$state" in synthesis_completed|synthesis_failed|missing_report) break;; prior_chain_missing|prior_launcher_missing) echo prior_chain_missing >"$here/cosim220_status.txt";exit 1;; esac
 if ! ps -p 396786 -o args= | grep -Fq "$yolo/launch.sh";then echo yolo_launcher_missing >"$here/cosim220_status.txt";exit 1;fi
 sleep 60
done
echo waiting_resources >"$here/cosim220_status.txt"
while :; do
 a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo); d=$(df -Pk "$here" | awk 'NR==2 {print $4}')
 if [ "$a" -ge 44040192 ] && [ "$d" -ge 52428800 ];then break;fi
 sleep 60
done
if [ "$(cat "$original/status.txt")" != synthesis_completed ] || [ ! -s "$original/rf_square_prj/solution1/syn/report/rf_square_csynth.rpt" ];then echo source_synthesis_missing >"$here/cosim220_status.txt";exit 1;fi
if ! diff -qr --exclude='*.so' --exclude='*.o' "$base/hls4ml_stream_fix_csim/firmware" "$original/firmware" >"$here/firmware_diff.txt";then echo firmware_changed >"$here/cosim220_status.txt";exit 1;fi
python3 - "$here" <<'PY' || { echo testbench_hash_mismatch >"$here/cosim220_status.txt"; exit 1; }
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);m=json.loads((p/'manifest.json').read_text());assert hashlib.sha256((p/'rf_square_test.cpp').read_bytes()).hexdigest()==m['testbench_sha256']
assert m['nchw_input_sha256']=='211a964c7561d9ec0b2e369954396ec8ff0ab04a59c439cef0371b5966cddce4'
assert m['reference_sha256']=='da35a5ab0161bae0236996853a405c7b3aba8f700df451ab99e67445d8259e08'
PY
if [ -e "$clone" ];then echo clone_already_exists >"$here/cosim220_status.txt";exit 1;fi
mkdir "$clone" || exit 1
echo copying_project >"$here/cosim220_status.txt"
rsync -a --exclude='*.so' --exclude='rf_square_prj/solution1/sim/' "$original/" "$clone/" >"$here/copy.log" 2>&1 || { echo clone_failed >"$here/cosim220_status.txt";exit 1; }
cp "$here/rf_square_test.cpp" "$clone/rf_square_test.cpp" || exit 1
printf '%s\n' 'array set opt { reset 0 csim 0 synth 0 cosim 1 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }' >"$clone/build_opt.tcl"
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -n 8192 || { echo file_limit_failed >"$here/cosim220_status.txt";exit 1; }
ulimit -v 33554432
ulimit -s unlimited
export OMP_NUM_THREADS=1
cd "$clone" || exit 1
date -u +%FT%TZ >"$here/cosim220_start_utc.txt";echo cosim_running >"$here/cosim220_status.txt"
/usr/bin/time -p -o "$here/cosim220_time.txt" nice -n 15 vitis_hls -f build_prj.tcl >"$here/cosim220.log" 2>&1
rc=$?;echo "$rc" >"$here/cosim220_exit.txt"
if [ "$rc" -ne 0 ];then echo cosim_failed >"$here/cosim220_status.txt";exit "$rc";fi
if ! grep -q 'TEST_PASS samples=220 scores=2420 tolerance=1e-4' "$here/cosim220.log";then echo missing_test_pass >"$here/cosim220_status.txt";exit 1;fi
report="$clone/rf_square_prj/solution1/sim/report/rf_square_cosim.rpt"
if [ ! -s "$report" ] || ! grep -F Verilog "$report" | grep -Fq Pass;then echo missing_cosim_pass >"$here/cosim220_status.txt";exit 1;fi
echo cosim_passed >"$here/cosim220_status.txt";date -u +%FT%TZ >"$here/cosim220_finish_utc.txt"
