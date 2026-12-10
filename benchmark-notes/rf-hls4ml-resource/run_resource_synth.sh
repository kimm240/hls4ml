#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/project"
source /tools/Xilinx/Vitis/2024.2/settings64.sh
ulimit -s unlimited
printf '%s\n' 'array set opt { reset 0 csim 0 synth 1 cosim 0 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }' > build_opt.tcl
vitis_hls -f build_prj.tcl
test -s rfint_prj/solution1/syn/report/rfint_csynth.rpt
echo RESOURCE_SYNTH_REPORT_PASS
