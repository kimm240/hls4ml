#!/bin/bash
set -u
workdir=/home/user/ai-toolchain-benchmark-20261208/engines/allo-docker-pull-20261211
available=$(df -PB1 "$workdir" | awk 'NR==2 {print $4}')
if [ "$available" -lt 107374182400 ]; then
 printf 'insufficient disk: %s\n' "$available" > "$workdir/status.txt"
 exit 1
fi
date -u +%FT%TZ > "$workdir/start_utc.txt"
/usr/bin/time -o "$workdir/time.txt" -f 'elapsed_seconds=%e exit=%x' docker pull 'chhzh123/allo@sha256:0e2bde6dc9e72c287bd31f7d3991c99358c2233197940f0504957a1a02bcec71' > "$workdir/pull.log" 2>&1
code=$?
printf 'exit=%s\n' "$code" > "$workdir/status.txt"
date -u +%FT%TZ > "$workdir/end_utc.txt"
exit "$code"
