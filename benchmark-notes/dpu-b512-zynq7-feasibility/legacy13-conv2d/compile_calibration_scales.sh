#!/bin/bash
set -eo pipefail
source /opt/vitis_ai/conda/etc/profile.d/conda.sh
conda activate vitis-ai-pytorch
out=/work/rf/vitis_ai/legacy33_vai13_calib_scales_20261211
arch=/work/rf/dpu_synthesis/dpu33_zynq7_b512_20261211/project/dpu33_project.gen/sources_1/ip/dpu33/arch.json
model=/work/rf/vitis_ai/legacy13_conv2d_calib_range_scales_20261211/SmallRFResNet_int.xmodel
mkdir -p "$out/compiled"
set +e
vai_c_xir -x "$model" -a "$arch" -o "$out/compiled" -n rf_legacy33 >"$out/compiler.log" 2>&1
rc=$?
set -e
cat "$out/compiler.log"
if [ "$rc" -ne 0 ] || grep -Eq '\[UNILOG\]\[FATAL\]|This program has crashed|Aborted' "$out/compiler.log" || [ ! -s "$out/compiled/rf_legacy33.xmodel" ]; then
  echo "MODEL_COMPILE_VALIDATION_FAILED process_rc=$rc"
  exit 1
fi
echo MODEL_COMPILE_VALIDATION_PASS
