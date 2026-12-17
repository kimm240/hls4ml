#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208
cd "$root" || exit 1
here="$root/rf/reboot_queue_retry48g_restart_20261217"
prior="$root/rf/reboot_queue_restart_20261217"
rbase="$root/rf/hls4ml_squarepool_fp32_20261214"
rnew="$rbase/hls4ml_resource_rf_serial_relu_retry48g_restart_20261217"
sbase="$root/models/smallcloudnet_beavercube"
snew="$sbase/hls4ml_serial_zynq25_retry48g_restart_20261217"
echo waiting_previous_queue > "$here/status.txt"
while [ "$(cat "$prior/status.txt" 2>/dev/null)" != queue_terminal ]; do
 if ! kill -0 6228 2>/dev/null || ! tr '\0' ' ' < /proc/6228/cmdline | grep -Fq 'reboot_queue_restart_20261217/run.sh'; then echo previous_queue_missing > "$here/status.txt"; exit 1; fi
 sleep 60
done
python3 - "$rbase/hls4ml_resource_rf_serial_relu_retry48g_20261216" "$rnew" "$sbase/hls4ml_serial_zynq25_retry48g_20261215" "$snew" <<'PY' || { echo identity_failed > "$here/status.txt"; exit 1; }
from pathlib import Path
import hashlib,sys
def m(root):
 p=Path(root); paths=[p/x for x in ('build_opt.tcl','build_prj.tcl','project.tcl','fixture_identity.json')]; paths += [f for d in ('firmware','tb_data') for f in (p/d).rglob('*') if f.is_file()]; return {str(f.relative_to(p)):hashlib.sha256(f.read_bytes()).hexdigest() for f in paths}
a,b,c,d=map(m,sys.argv[1:]); assert a and a==b and c and c==d
PY
echo rf_retry48g > "$here/status.txt"
bash "$rnew/run_synth.sh" > "$here/rf_launcher.log" 2>&1
printf '%s\n' "$?" > "$here/rf_exit.txt"
echo smallcloud_waiting_resources > "$here/status.txt"
while :; do a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo); d=$(df -Pk "$snew" | awk 'NR==2 {print $4}'); [ "$a" -ge 57671680 ] && [ "$d" -ge 52428800 ] && break; sleep 60; done
echo smallcloud_synthesis > "$here/status.txt"
bash "$snew/launch.sh" > "$here/smallcloud_launcher.log" 2>&1
printf '%s\n' "$?" > "$here/smallcloud_exit.txt"
if [ "$(cat "$snew/status.txt" 2>/dev/null)" = synthesis_completed ]; then echo smallcloud_cosim > "$here/status.txt"; bash "$sbase/hls4ml_serial_cosim1_retry48g_restart_20261217/run_cosim.sh" > "$here/smallcloud_cosim_launcher.log" 2>&1; printf '%s\n' "$?" > "$here/smallcloud_cosim_exit.txt"; fi
echo attempts_terminal > "$here/status.txt"
