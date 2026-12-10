#!/bin/bash
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/hls4ml_safe_names || exit 1
/usr/bin/time -p /home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python validate_compact_codegen.py > compact_codegen_mapping_check.log 2>&1
rc=$?
echo "EXIT=$rc" >> compact_codegen_mapping_check.log
exit "$rc"
