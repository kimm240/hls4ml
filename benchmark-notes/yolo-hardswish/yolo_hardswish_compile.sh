#!/bin/bash
source /opt/vitis_ai/conda/etc/profile.d/conda.sh
conda activate vitis-ai-pytorch
out=/work/yolo/vitis_ai_hardswish_zero_20261210
mkdir -p "$out/compiled"
TIMEFORMAT='wall_seconds %R'
{ time vai_c_xir -x "$out/DetectionModel_int.xmodel" -a /opt/vitis_ai/compiler/arch/DPUCZDX8G/ZCU104/arch.json -o "$out/compiled" -n yolo_expanded; } > "$out/compile.log" 2>&1
rc=$?
printf '%s\n' "$rc" > "$out/compile_exit.txt"
if [ "$rc" -eq 0 ]; then
  python /work/yolo/yolo_hardswish_partition.py > "$out/partition.log" 2>&1
  exit $?
fi
exit "$rc"
