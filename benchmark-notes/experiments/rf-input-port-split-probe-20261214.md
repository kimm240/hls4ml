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

## Full RF model C simulation of candidate

A separate copy of the exact integer RF hls4ml source changed only the `rf_input` reshape directive shown above; all other firmware files compared byte-for-byte equal. The original synthesis continued unchanged. On the same 220 input signals, Vitis HLS C simulation exited 0 in 55.16 s wall under concurrent workloads. The 2,420 logged scores match the original candidate's C-simulation outputs numerically exactly (maximum difference 0). This is C simulation, where HLS interface pragmas do not test RTL port behavior; candidate full-model synthesis and C/RTL co-simulation remain unrun. The generated micro-test interface is addressed memory and changes integration requirements.

Remote candidate: `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_rf_input_reshape128_20261214/`. SHA-256 original `rfint.cpp`: `95f24fdc425f451183b8a549cea145d690b738c68505ad47babb31c093a3df6a`; candidate `rfint.cpp`: `85d953d81c85d74b5b2c58f009b422a46f208f607b55db0491c4fd7749cd0470`; input fixture: `5b000c5d8bbd0ef65bd9766e722b2e3caff2ca018699f5eb46e37b5099272f98`; baseline C-sim output: `74d03ef1dd384c23aa5df567c0a54118bf16ba77a1c56d8fd694b65de9c24149`. Build used the copied project `build_prj.tcl` with `csim=1`, `synth=cosim=0`, target xc7z020 and 40 ns.

## Conditional full-model synthesis queue

The C-simulated candidate is copied to `rf/hls4ml_rf_input_reshape128_synth_20261214` on the remote PC. Launcher PID 414593 waits for the original full-model synthesis and, if it succeeds, its three-input RTL co-simulation. If both original stages pass it exits without running the candidate; if either fails it waits for the already queued 220-input stream co-simulation to reach a terminal state, then for at least 52 GiB available RAM and 50 GiB disk. It verifies the candidate top hash before launching Vitis HLS synthesis with a 44 GiB virtual-memory cap and a 40 ns target. Missing upstream launchers stop the fallback rather than being interpreted as test results. Launcher SHA-256 `774d3b973695052327a11417a9919b5d85be46e8fb3e0d9b1b70fab0790ee212`; shell syntax was checked. The original synthesis subsequently failed with a 32 GiB address-space limit; the fallback now waits for the earlier stream co-simulation. Later queue transitions and full-model synthesis/cosimulation have not yet been tested. A successful fallback synthesis alone would still not validate the modified RTL interface.

## Conditional RTL check

A separate launcher PID 414687 waits for the conditional full-model candidate synthesis. If the original route passes, it skips; if candidate synthesis succeeds it checks fixture and top hashes, takes the first three inputs, and launches Verilog C/RTL co-simulation. It requires both the tool PASS and a Verilog PASS report, then compares all 33 logged scores numerically exactly to the same fixture. A shell trap restores the 220-input fixture and synthesis options; abrupt SIGKILL or power loss may require manual restoration. It is waiting for candidate synthesis; later transitions and candidate full-model RTL remain untested. Candidate launcher SHA-256 `370cbdb4e66f4aade27ab80426accc7f42d5c1ce9ce76514eb2e382ebf51ed45`. The 3-input result, if it passes, will not establish 220-input RTL or physical FPGA behavior.

The original 32 GiB run failed with an HLS out-of-memory exception during RTL generation (see `rf-hls4ml-integer-32g-oom-20261214.md`). After that result, the queued candidate's synthesis limit was raised from 32 to 44 GiB and its minimum available-memory guard from 42 to 52 GiB; these are planning limits, not observed peaks or proof of success. Watchers were restarted with the PIDs above. The candidate also changes input reshape, so its results cannot isolate the effect of the memory-limit change.
