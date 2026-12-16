#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208
p="$root/rf/hls4ml_squarepool_fp32_20261214/hls4ml_resource_rf_serial_relu_retry48g_20261216"
q="$root/rf/reboot_synthesis_queue_20261216/status.txt"
echo waiting_for_queue > "$p/status.txt"
while [ "$(cat "$q" 2>/dev/null)" != attempts_terminal ]; do sleep 60; done
python3 - "$root/rf/hls4ml_squarepool_fp32_20261214/hls4ml_resource_rf_serial_relu_reboot_20261215" "$p" <<'CHECK' || { echo identity_failed > "$p/status.txt"; exit 1; }
from pathlib import Path
import hashlib,sys
def manifest(root):
 p=Path(root); files=[p/x for x in ('build_opt.tcl','build_prj.tcl','project.tcl','rf_square_test.cpp','fixture_identity.json')]; files += [f for d in ('firmware','tb_data') for f in (p/d).rglob('*') if f.is_file()]; return {str(f.relative_to(p)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
a,b=map(manifest,sys.argv[1:]); assert a and a==b
CHECK
bash "$p/run_synth.sh"
