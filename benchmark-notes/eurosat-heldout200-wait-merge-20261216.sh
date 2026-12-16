#!/bin/bash
set -u
cd "$(dirname "$0")"
echo waiting > merge_status.txt
while :; do
 ready=1
 for spec in 'rows_044_096 9312' 'rows_096_148 9289' 'rows_148_200 9290'; do
  set -- $spec
  state=$(cat "$1/status.txt" 2>/dev/null || true)
  if [ "$state" = completed ]; then continue; fi
  if [ "$state" = failed ]; then echo "shard_failed_$1" > merge_status.txt; exit 1; fi
  if ! kill -0 "$2" 2>/dev/null || ! tr '\0' ' ' < "/proc/$2/cmdline" | grep -Fq "$1/run.sh"; then echo "shard_process_missing_$1" > merge_status.txt; exit 1; fi
  ready=0
 done
 [ "$ready" -eq 1 ] && break
 sleep 60
done
echo merging > merge_status.txt
/home/user/ai-toolchain-benchmark-20261208/hls4ml-isolated-py312/bin/python merge.py > merge.log 2>&1
rc=$?
if [ "$rc" -eq 0 ]; then echo completed > merge_status.txt; else echo "merge_failed_$rc" > merge_status.txt; fi
exit "$rc"
