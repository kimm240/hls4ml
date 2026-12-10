#!/bin/bash
set -e
cd "$(dirname "$0")"
source /tools/Xilinx/Vitis/2024.2/settings64.sh
ulimit -s unlimited
py=/home/user/ai-toolchain-benchmark-20261208/hls4ml-isolated-py312/bin/python
"$py" prepare_csim.py
cd project
vitis_hls -f build_prj.tcl > ../csim.log 2>&1
cd ..
"$py" check_csim.py
