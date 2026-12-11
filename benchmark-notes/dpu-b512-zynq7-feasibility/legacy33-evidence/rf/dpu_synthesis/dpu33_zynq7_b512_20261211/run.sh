#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source /tools/Xilinx/Vivado/2024.2/settings64.sh
vivado -mode batch -source run.tcl
