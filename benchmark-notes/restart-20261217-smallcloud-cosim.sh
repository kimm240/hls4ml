#!/bin/bash
set -u
here="$(cd "$(dirname "$0")" && pwd)"
prj="/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube/hls4ml_serial_zynq25_retry48g_restart_20261217"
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
for name,key in [('tb_input_features.dat','input_sha256'),('tb_output_predictions.dat','expected_sha256')]:
 q=p/'tb_data'/name; assert hashlib.sha256(q.read_bytes()).hexdigest()==r[key] and len(q.read_text().splitlines())==8
assert not (p/'tb_data/rtl_cosim_results.log').exists()
PY
for name in tb_input_features.dat tb_output_predictions.dat; do cp "$prj/tb_data/$name" "$here/$name.all8" || exit 1; done
cp "$prj/build_opt.tcl" "$here/build_opt.synth.tcl" || exit 1
restore() { for name in tb_input_features.dat tb_output_predictions.dat; do cp "$here/$name.all8" "$prj/tb_data/$name"; done; cp "$here/build_opt.synth.tcl" "$prj/build_opt.tcl"; }
trap restore EXIT
for name in tb_input_features.dat tb_output_predictions.dat; do head -n 1 "$here/$name.all8" >"$prj/tb_data/$name" || exit 1; done
printf '%s\n' 'array set opt { reset 0 csim 0 synth 0 cosim 1 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }' >"$prj/build_opt.tcl"
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -n 16384 || { echo file_limit_failed >"$here/status.txt"; exit 1; }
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
if [ ! -s "$prj/smallcloud_prj/solution1/sim/report/smallcloud_cosim.rpt" ]; then echo missing_report >"$here/status.txt"; exit 1; fi
python3 - "$prj/tb_data/rtl_cosim_results.log" "$here/tb_output_predictions.dat.all8" "$here/check.json" <<'PY'
import json,math,sys
from pathlib import Path
got=[float(x) for x in Path(sys.argv[1]).read_text().split()]; want=[float(x) for x in Path(sys.argv[2]).read_text().split()[:4096]]
assert len(got)==len(want)==4096 and all(math.isfinite(x) for x in got)
d=[abs(a-b) for a,b in zip(got,want)]; r={'samples':1,'scores':4096,'tolerance':1e-5,'max_abs_error':max(d),'within_tolerance':sum(x<=1e-5 for x in d),'passed':all(x<=1e-5 for x in d),'scope':'one exploratory image full-model RTL cosimulation; not ground truth or board inference'}
Path(sys.argv[3]).write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(0 if r['passed'] else 1)
PY
rc=$?; if [ "$rc" -ne 0 ]; then echo score_mismatch >"$here/status.txt"; exit "$rc"; fi
echo cosim_passed >"$here/status.txt"; date -u +%FT%TZ >"$here/finish_utc.txt"
