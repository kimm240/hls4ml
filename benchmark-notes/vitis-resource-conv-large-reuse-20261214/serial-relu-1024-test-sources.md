# 1,024-element serial ReLU unit: test sources

These are the exact test and launch files from the running experiment. Place the candidate hls4ml `nnet_utils` directory at `serial/` before running; it is the generated directory used by the RF resource-strategy project with the adjacent `serial-relu-candidate.patch` applied. The full generated headers and weights are not bundled here. The script requires Vitis HLS 2024.2 at the stated experiment-PC path. RTL co-simulation and final synthesis results were pending when recorded.

## Kernel

```cpp
#include "nnet_activation.h"
struct relu_cfg : nnet::activ_config {
    static const unsigned n_in = 1024;
    static const unsigned reuse_factor = 64;
};
void relu_kernel(float input[1024], float output[1024]) {
#pragma HLS ARRAY_PARTITION variable=input complete dim=1
#pragma HLS ARRAY_PARTITION variable=output complete dim=1
    nnet::relu<float, float, relu_cfg>(input, output);
}

```

## Testbench

```cpp
#include <cstdio>
void relu_kernel(float input[1024], float output[1024]);
int main() {
  for (int sample=0; sample<3; ++sample) {
    float in[1024], out[1024];
    for (int i=0; i<1024; ++i) in[i]=(float)((i*7+sample*11)%31-15)*0.125f;
    relu_kernel(in,out);
    for (int i=0; i<1024; ++i) {
      float expected=in[i]>0?in[i]:0;
      if (out[i]!=expected) {std::printf("FAIL sample=%d i=%d\n",sample,i);return 1;}
    }
  }
  std::puts("PASS 3 vectors 3072 values");
  return 0;
}

```

## HLS Tcl

```tcl
set variant $::env(RELU_VARIANT)
open_project -reset "prj_$variant"
set_top relu_kernel
add_files kernel.cpp -cflags "-I[file normalize $variant]"
add_files -tb tb.cpp
open_solution -reset solution1 -flow_target vivado
set_part xc7z020clg400-1
create_clock -period 40
csim_design
csynth_design
cosim_design -rtl verilog
exit

```

## Launcher

```bash
#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1
set +u
source /tools/Xilinx/Vitis/2024.2/settings64.sh
set -u
ulimit -v 8388608
ulimit -s unlimited
export OMP_NUM_THREADS=1 RELU_VARIANT=serial
echo running >status.txt
/usr/bin/time -p -o elapsed.txt nice -n 15 vitis_hls -f run.tcl >run.log 2>&1
rc=$?
echo "$rc" >exit.txt
if [ "$rc" -eq 0 ]; then echo completed >status.txt; else echo failed >status.txt; fi
exit "$rc"

```
