#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1
for s in rows_044_096 rows_096_148 rows_148_200; do
 while :; do
  state=$(cat "$s/status.txt" 2>/dev/null || true)
  [ "$state" = completed ] && break
  if [ "$state" = failed ]; then echo "failed_$s" > merge_status.txt; exit 1; fi
  if ! pgrep -f "bash .*/heldout200_shards_restart_20261217/$s/run.sh" >/dev/null; then echo "missing_$s" > merge_status.txt; exit 1; fi
  sleep 60
 done
done
/home/user/ai-toolchain-benchmark-20261208/hls4ml-isolated-py312/bin/python merge.py > merge.log 2>&1
rc=$?
if [ "$rc" -eq 0 ]; then echo completed > merge_status.txt; else echo "merge_failed_$rc" > merge_status.txt; fi
exit "$rc"
