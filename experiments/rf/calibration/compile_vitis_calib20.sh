#!/bin/bash
set +e
source /opt/vitis_ai/conda/etc/profile.d/conda.sh
conda activate vitis-ai-pytorch
out=/work/rf/vitis_ai/tune_calib20_20261210
mkdir -p "$out/compiled_zcu104"
vai_c_xir -x "$out/quant/SmallRFResNet_int.xmodel" -a /opt/vitis_ai/compiler/arch/DPUCZDX8G/ZCU104/arch.json -o "$out/compiled_zcu104" -n rf_calib20 > "$out/compile_zcu104.log" 2>&1
rc=$?
printf '%s\n' "$rc" > "$out/compile_zcu104_exit.txt"
exit "$rc"
