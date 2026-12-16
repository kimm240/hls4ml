#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208
here="$root/rf/reboot_synthesis_queue_20261216"
run_synth(){ echo "synth_$1" >"$here/status.txt"; bash "$root/rf/$1/run_synth.sh"; }
run_synth hls4ml_rf_input_reshape128_synth_reboot_20261216
run_synth hls4ml_rf_static_integer_retry44g_reboot_20261215
for pair in 'hls4ml_rf_input_reshape128_synth_reboot_20261216 hls4ml_rf_input_reshape128_cosim3_reboot_20261216' 'hls4ml_rf_static_integer_retry44g_reboot_20261215 hls4ml_rf_static_integer_retry44g_cosim3_reboot_20261215'; do
 set -- $pair
 if [ "$(cat "$root/rf/$1/status.txt" 2>/dev/null)" = synthesis_completed ]; then echo "cosim_$2" >"$here/status.txt"; bash "$root/rf/$2/run_cosim.sh"; else echo skipped_synthesis_not_completed >"$root/rf/$2/status.txt"; fi
done
for n in rf/hls4ml_squarepool_fp32_20261214/hls4ml_resource_rf_serial_relu_reboot_20261215 yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_reboot_20261215; do echo "synth_$n" >"$here/status.txt"; bash "$root/$n/run_synth.sh"; done
base="$root/rf/hls4ml_squarepool_fp32_20261214"
if [ "$(cat "$base/hls4ml_resource_rf_serial_relu_reboot_20261215/status.txt" 2>/dev/null)" = synthesis_completed ]; then echo serial_cosim >"$here/status.txt"; bash "$base/hls4ml_serial_relu_cosim3_reboot_20261215/run_cosim.sh"; else echo skipped_synthesis_not_completed >"$base/hls4ml_serial_relu_cosim3_reboot_20261215/status.txt"; fi
echo stream_cosim220 >"$here/status.txt"; bash "$base/hls4ml_tb_stream_matched220_reboot_20261215/run_cosim.sh"
p="$root/models/smallcloudnet_beavercube/hls4ml_serial_zynq25_retry48g_20261215"
echo smallcloud_waiting_resources >"$here/status.txt"
while :; do a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo); d=$(df -Pk "$p" | awk 'NR==2 {print $4}'); [ "$a" -ge 57671680 ] && [ "$d" -ge 52428800 ] && break; sleep 60; done
python3 - "$root/models/smallcloudnet_beavercube/hls4ml_serial_zynq25_reboot_20261215" "$p" <<'PY' || { echo smallcloud_identity_failed >"$here/status.txt"; exit 1; }
from pathlib import Path
import hashlib,sys
def manifest(s):
 p=Path(s)/'firmware';return {str(f.relative_to(p)):hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file()}
a,b=map(manifest,sys.argv[1:]);assert a and a==b
PY
echo smallcloud_synthesis >"$here/status.txt"; bash "$p/launch.sh"
if [ "$(cat "$p/status.txt" 2>/dev/null)" = synthesis_completed ]; then echo smallcloud_cosim >"$here/status.txt"; bash "$root/models/smallcloudnet_beavercube/hls4ml_serial_cosim1_retry48g_20261215/run_cosim.sh"; fi
echo attempts_terminal >"$here/status.txt"
