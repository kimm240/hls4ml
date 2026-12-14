# RF input reshape interface probe (2026-12-14)

The in-progress full integer RF hls4ml synthesis warned that complete reshape of 256 `ap_int<32>` elements produces an 8192-bit port, exceeding the reported 8191-bit limit. This independent micro-test checks a candidate interface change, not the RF model or its accuracy. The running full model was not modified.

On Vitis HLS 2024.2, target `xc7z020clg400-1`, 40 ns clock, use:

```cpp
#include <ap_int.h>
void split_probe(ap_int<32> x[256], ap_int<32> y[256]) {
#pragma HLS ARRAY_RESHAPE variable=x cyclic factor=128 dim=1
#pragma HLS INTERFACE ap_vld port=x,y
 for (int i=0;i<256;i++) y[i]=x[i];
}
```

Testbench fills x[i] = i - 128 and checks all 256 output elements. Config: `part=xc7z020clg400-1`, `[hls]`, `clock=40ns`, `flow_target=vivado`, `syn.top=split_probe`, `syn.file=top.cpp`, `tb.file=tb.cpp`. Commands: `v++ --compile --mode hls --config hls_config.cfg --work_dir split_probe`, then `vitis-run --mode hls --config hls_config.cfg --work_dir split_probe --cosim`. No csim/cosim arguments were specified. The first config mistakenly placed `clock` outside `[hls]`; parsing failed and the corrected config above was used.

HLS synthesis exited 0 (38.70 s wall including export); generated Verilog has a 4096-bit `x_q0` and one-bit `x_address0`: an addressed two-word memory interface, not two independent input ports. Verilog XSim C/RTL co-simulation exited 0 and passed the 256-element test (256 simulated cycles; interval unavailable for one transaction), 55.96 s wall. Concurrent workloads affect wall time. This does not establish full-model synthesis, output equivalence, routing, board latency, or compatibility with the existing RF integration. Full-model memory access patterns and the changed top-level interface must be validated before adopting the candidate.

Remote artifacts: `/home/user/ai-toolchain-benchmark-20261208/rf/input_port_split_probe_20261214/`. SHA-256: top.cpp `2f942788d892f03c9becc839d0e20109bcc5b23e3cdd41c03d2ca174e3a3751d`; tb.cpp `d6955aa6cf1f43f0f56e878d532254dbe884e758cdd33ef6f969e47ea2eec9e3`; hls_config.cfg `c8d0e1db8ec1386c4d22c1361edc9fbea366ffca9cefeafcd6375cbf35dc0038`.
