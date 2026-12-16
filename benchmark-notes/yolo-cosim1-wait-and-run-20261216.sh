#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208
here="$root/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_cosim1_20261216"
src="$root/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_reboot_20261215"
clone="$here/isolated_project"
queue="$root/rf/reboot_synthesis_queue_20261216/status.txt"
echo waiting_yolo_synthesis > "$here/status.txt"
while :; do
 state=$(cat "$src/status.txt" 2>/dev/null || true)
 case "$state" in synthesis_completed) break;; synthesis_failed|missing_report) echo skipped_yolo_synthesis_failed > "$here/status.txt"; exit 0;; esac
 if ! kill -0 3001 2>/dev/null; then echo yolo_queue_process_missing > "$here/status.txt"; exit 1; fi
 sleep 60
done
if [ ! -s "$src/myproject_prj/solution1/syn/report/myproject_csynth.rpt" ]; then echo source_report_missing > "$here/status.txt"; exit 1; fi
echo waiting_other_jobs > "$here/status.txt"
while [ "$(cat "$queue" 2>/dev/null)" != attempts_terminal ]; do
 if ! kill -0 3001 2>/dev/null; then echo queue_process_missing > "$here/status.txt"; exit 1; fi
 sleep 60
done
while kill -0 8219 2>/dev/null; do sleep 60; done
echo waiting_resources > "$here/status.txt"
while :; do
 a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo); d=$(df -Pk "$here" | awk 'NR==2 {print $4}')
 [ "$a" -ge 44040192 ] && [ "$d" -ge 52428800 ] && break
 sleep 60
done
python3 - "$src" <<'PY' || { echo fixture_identity_failed > "$here/status.txt"; exit 1; }
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]); m=json.loads((p/'fixture_identity.json').read_text())
for f,k in [('tb_data/tb_input_features.dat','input_text_sha256'),('tb_data/tb_output_predictions.dat','expected_text_sha256')]:
 h=hashlib.sha256()
 with (p/f).open('rb') as inp:
  for chunk in iter(lambda:inp.read(1048576),b''): h.update(chunk)
 assert h.hexdigest()==m[k]
PY
[ ! -e "$clone" ] || { echo clone_already_exists > "$here/status.txt"; exit 1; }
mkdir "$clone" || exit 1
echo copying_project > "$here/status.txt"
rsync -a --exclude='*.so' --exclude='myproject_prj/solution1/sim/' "$src/" "$clone/" > "$here/copy.log" 2>&1 || { echo copy_failed > "$here/status.txt"; exit 1; }
printf '%s\n' 'array set opt { reset 0 csim 0 synth 0 cosim 1 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }' > "$clone/build_opt.tcl"
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -n 8192 || { echo file_limit_failed > "$here/status.txt"; exit 1; }
ulimit -v 33554432
ulimit -s unlimited
export OMP_NUM_THREADS=1
cd "$clone" || exit 1
echo cosim_running > "$here/status.txt"; date -u +%FT%TZ > "$here/start_utc.txt"
/usr/bin/time -p -o "$here/time.txt" nice -n 15 vitis_hls -f build_prj.tcl > "$here/cosim.log" 2>&1
rc=$?; echo "$rc" > "$here/exit.txt"; date -u +%FT%TZ > "$here/finish_utc.txt"
if [ "$rc" -ne 0 ]; then echo cosim_failed > "$here/status.txt"; exit "$rc"; fi
report="$clone/myproject_prj/solution1/sim/report/myproject_cosim.rpt"
if [ ! -s "$report" ] || ! grep -F Verilog "$report" | grep -Fq Pass; then echo missing_cosim_pass > "$here/status.txt"; exit 1; fi
echo cosim_tool_passed_output_comparison_pending > "$here/status.txt"
