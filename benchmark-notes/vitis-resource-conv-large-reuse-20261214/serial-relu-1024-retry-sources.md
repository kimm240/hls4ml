# 1,024-element ReLU C/RTL retry sources

These are the exact retry scripts used after the first test-vector generation failed with `EMFILE`. The existing `prj_serial/solution1` synthesis project, generated from the test sources and candidate header described in adjacent notes, must be present. Vitis HLS 2024.2 is expected at the experiment-PC path. The launcher requests an 8,192 open-file limit; it may fail if the host hard limit is lower. This retry preserves the original failure log and does not rerun synthesis. C/RTL outcome was pending when this note was created.

```tcl
open_project prj_serial
open_solution solution1
cosim_design -rtl verilog
exit

```

```bash
#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -n 8192 || { echo file_limit_failed >retry_status.txt; exit 1; }
ulimit -v 8388608
ulimit -s unlimited
export OMP_NUM_THREADS=1
echo running >retry_status.txt
date -u +%FT%TZ >retry_start_utc.txt
/usr/bin/time -p -o retry_time.txt nice -n 15 vitis_hls -f retry_cosim.tcl >retry.log 2>&1
rc=$?
echo "$rc" >retry_exit.txt
if [ "$rc" -eq 0 ] && grep -q "C/RTL co-simulation finished: PASS" retry.log; then echo passed >retry_status.txt; else echo failed >retry_status.txt; fi
date -u +%FT%TZ >retry_finish_utc.txt
exit "$rc"

```
