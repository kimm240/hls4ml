#!/bin/bash
source /opt/vitis_ai/conda/etc/profile.d/conda.sh
conda activate vitis-ai-pytorch
for variant in last16 last32 all57; do
  export YOLO_APPROX_VARIANT="$variant"
  python /work/yolo/yolo_raw_head_partial.py
  python /work/yolo/yolo_raw_head_partial_compile.py
done
