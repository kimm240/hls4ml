#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208
cd "$root" || exit 1
here="$root/rf/reboot_queue_restart_20261217"
yolo="$root/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_restart_20261217"
echo waiting_yolo_synthesis > "$here/status.txt"
while kill -0 2928 2>/dev/null && tr '\0' ' ' < /proc/2928/cmdline | grep -Fq 'cap64_scalar_zcu104_restart_20261217/run_synth.sh'; do sleep 60; done
state=$(cat "$yolo/status.txt" 2>/dev/null || true)
case "$state" in synthesis_completed|synthesis_failed|missing_report) ;; *) echo "yolo_unconfirmed_$state" > "$here/status.txt"; exit 1;; esac
printf '%s\n' "$state" > "$here/yolo_terminal.txt"
echo rf_stream_cosim220 > "$here/status.txt"
bash "$root/rf/hls4ml_squarepool_fp32_20261214/hls4ml_tb_stream_matched220_reboot_20261215/run_cosim.sh" > "$here/rf_launcher.log" 2>&1
printf '%s\n' "$?" > "$here/rf_exit.txt"
if [ "$state" = synthesis_completed ]; then
 echo yolo_cosim > "$here/status.txt"
 bash "$root/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_cosim1_restart_20261217/run_after_rf.sh" > "$here/yolo_cosim_launcher.log" 2>&1
 printf '%s\n' "$?" > "$here/yolo_cosim_exit.txt"
else echo skipped_synthesis_failed > "$here/yolo_cosim_skip.txt"; fi
echo queue_terminal > "$here/status.txt"
