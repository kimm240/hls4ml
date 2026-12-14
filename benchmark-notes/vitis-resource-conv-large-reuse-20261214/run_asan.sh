#!/usr/bin/env bash
# Usage: run_asan.sh BASELINE_FIRMWARE CANDIDATE_FIRMWARE VITIS_INCLUDE
set -u
if [ "$#" -ne 3 ]; then echo "usage: $0 BASELINE_FIRMWARE CANDIDATE_FIRMWARE VITIS_INCLUDE" >&2; exit 2; fi
base=$1; candidate=$2; inc=$3
cd "$(dirname "$0")" || exit 1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for v in baseline candidate; do
  if [ "$v" = baseline ]; then fw=$base; else fw=$candidate; fi
  g++ -std=c++14 -O0 -g -fsanitize=address -fno-omit-frame-pointer -I"$fw" -I"$inc" conv_resource_test.cpp -o "$tmp/$v" || exit 1
  ASAN_OPTIONS=detect_leaks=0 "$tmp/$v" >"$tmp/$v.log" 2>&1
  rc=$?
  if [ "$v" = baseline ]; then
    if [ "$rc" -eq 0 ] || ! grep -q 'AddressSanitizer: stack-buffer-overflow' "$tmp/$v.log"; then cat "$tmp/$v.log"; exit 1; fi
    echo "baseline: expected stack-buffer-overflow detected"
  else
    if [ "$rc" -ne 0 ]; then cat "$tmp/$v.log"; exit 1; fi
    cat "$tmp/$v.log"
  fi
done
g++ -std=c++14 -O0 -g -fsanitize=address -fno-omit-frame-pointer -I"$candidate" -I"$inc" conv_resource_extended.cpp -o "$tmp/extended" || exit 1
ASAN_OPTIONS=detect_leaks=0 "$tmp/extended"
