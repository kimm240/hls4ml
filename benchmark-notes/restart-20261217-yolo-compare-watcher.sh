#!/bin/bash
set -u
root=/home/user/ai-toolchain-benchmark-20261208
here="$root/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_cosim1_restart_20261217"
ref="$root/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_restart_20261217"
comparator="$root/yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_cosim1_20261216/compare_raw_heads.py"
echo waiting_queue > "$here/comparison_status.txt"
while kill -0 6228 2>/dev/null && tr '\0' ' ' < /proc/6228/cmdline | grep -Fq 'rf/reboot_queue_restart_20261217/run.sh'; do sleep 60; done
state=$(cat "$here/status.txt" 2>/dev/null || true)
if [ "$state" != cosim_tool_passed_output_comparison_pending ]; then printf 'not_compared_cosim_state_%s\n' "$state" > "$here/comparison_status.txt"; exit 0; fi
mapfile -d '' files < <(find "$here/isolated_project" -type f -name rtl_cosim_results.log -size +0c -print0)
if [ "${#files[@]}" -ne 1 ]; then printf 'not_compared_found_%s_rtl_dumps\n' "${#files[@]}" > "$here/comparison_status.txt"; exit 1; fi
printf '%s\n' "${files[0]}" > "$here/comparison_rtl_path.txt"
echo comparison_running > "$here/comparison_status.txt"
"$root/hls4ml-isolated-py312/bin/python" "$comparator" --rtl "${files[0]}" --reference "$ref/tb_data/tb_output_predictions.dat" --fixture-identity "$ref/fixture_identity.json" --output "$here/comparison.json" > "$here/comparison.log" 2>&1
rc=$?
if [ "$rc" -eq 0 ]; then echo comparison_metrics_recorded_tolerance_unset > "$here/comparison_status.txt"; else echo comparison_failed > "$here/comparison_status.txt"; fi
exit "$rc"
