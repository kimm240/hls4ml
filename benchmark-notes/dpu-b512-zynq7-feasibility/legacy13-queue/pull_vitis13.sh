#!/bin/bash
set -u
cd /home/user/ai-toolchain-benchmark-20261208
start=$(date -u +%FT%TZ)
printf 'state=running\nstart_utc=%s\n' "$start" > timing/vitis_ai13_pull.status
/usr/bin/time -p -o timing/vitis_ai13_pull.time sudo -S -p '' docker pull xilinx/vitis-ai-cpu:1.3.411 > timing/vitis_ai13_pull.log 2>&1
rc=$?
printf 'state=finished\nstart_utc=%s\nend_utc=%s\nexit_code=%s\n' "$start" "$(date -u +%FT%TZ)" "$rc" > timing/vitis_ai13_pull.status
exit "$rc"
