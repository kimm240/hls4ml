# ZCU104-target simulation and FPGA compilation comparison

This is an **FPGA part-targeted simulation and out-of-context synthesis**, not a measurement on a physical ZCU104 board. Device: xczu7ev-ffvc1156-2-e, Vivado/Vitis HLS 2024.2; input and output timing constraints, PS/AXI transport, routed clock trees and power are generally not included. The 2024.2 Zynq UltraScale+ device data was added and the device was recognized. All experiments are AI-assisted; coding/development time was not recorded. Reports are in `reports/`.

## Real satellite imaging IP: OpenCompact CCSDS-123 compressor

[OpenCompact](https://github.com/open-space-hdl/opencompact) commit d354d46f, lossless c01 configuration, full RTL, 32x12x16 unsigned 16-bit samples. Four GHDL 4.1 test cases passed against the project's CNES-derived golden bytes (including backpressure). Project's OOC implementation **placed and routed** at 10 ns: LUT 12717, FF 4425, DSP 7, 0.5 BRAM tiles; WNS +2.945 ns, zero failing setup endpoints. Constraints cover register-to-register paths and lack port delays; this does not prove timing for a complete board design. Do not use the original summary's DSP count of 63: it counted internal DSP primitives; actual Vivado utilization reports 7. See [the separate DSP fix](https://github.com/kimm240/opencompact/blob/fix/vivado-ooc-dsp-count/VIVADO_DSP_EXPERIMENT.md). CPU Python reference produced the same 8732 bytes in a median 82.018ms (10 concurrent-load runs), but it is an unoptimized reference on a different processor and not an end-to-end FPGA comparison. The implementation itself was not an HLS4ML/FINN workload.

## Five kernel prototypes: Vitis HLS vs handwritten RTL

For each row, numeric operations, test inputs, target FPGA and Vivado version match. Both manual RTL and Vitis HLS C/RTL simulation passed. The LUT/FF figures are post-logic-synthesis, not placed or routed. HLS and RTL have different control protocols/register placement, so these are not controlled comparisons of language efficiency. Sobel/FIR/FFT are input-window primitives and not full streaming applications. The channel-code primitive uses bit ordering and output inversion explicitly described in its source; it is not a complete CCSDS transmitter. CRC used one known 9-byte test vector, whereas channel-code tests exhaust all 128 states/inputs, Sobel/FIR use 1000 random windows and FFT 256 vectors.

| Primitive | Vitis HLS LUT / FF | Manual RTL LUT / FF | HLS RTL cosim latency / interval |
|---|---:|---:|---:|
| Sobel 3x3 | 85 / 0 | 93 / 12 | 0 / 0 cycles: combinational |
| 8-tap FIR | 151 / 0 | 274 / 33 | 0 / 0 cycles: combinational |
| Rate-1/2 convolutional-code step | 10 / 6 | 2 / 9 | 6 / 7 cycles |
| CRC-16 byte update | 17 / 20 | 12 / 17 | 7 / 8 cycles |
| Complex four-point FFT | 296 / 0 | 296 / 145 | 0 / 0 cycles: combinational |

All have zero DSP and BRAM use. Zero cycles in a combinational HLS report do not mean zero physical delay; the manual RTL variants register outputs. Test coverage varies as described; one test vector is not an exhaustive CRC test.

## RF ResNet full model

Same small learned ResNet, 32-bit fixed-point configurations, 16 ns target. The direct-HLS design uses AXI memory; hls4ml uses streams with internal weights and manual model-specific ONNX layout rewriting. They differ in arithmetic details, testbench and transaction overlap. Both paths' earlier C simulation agreed with float reference top-1 on 219/220 examples; this doesn't establish bitwise equivalence. On this target both C/RTL simulations pass. Direct HLS one transaction reports 158728 cycles; hls4ml cosim latency is NA.

| Implementation | LUT | FF | DSP | BRAM tiles | Post-synthesis WNS |
|---|---:|---:|---:|---:|---:|
| Direct Vitis HLS | 3918 | 5572 | 8 | 4.5 | +10.516ns |
| hls4ml -> Vitis HLS | 21656 | 31895 | 12 | 12 | +11.120ns |

These are OOC post-synthesis results and not comparable end-to-end latency. Both hls4ml build scripts emit caught errors about unsupported `config_array_partition -maximum_size`; execution continues and tests passed, but the ignored configuration is a limitation that needs fixing.

## Same QONNX quantized first convolution, not the full model

FINN and hls4ml start from the same 4-bit QONNX graph and same learned parameters, with different graph layouts, arithmetic details, scheduling and interfaces. FINN actual RTL output matched QONNX exactly for three RF inputs; separate two-frame RTL performance reports latency 8249 cycles and frame interval 6144. hls4ml C output against QONNX has maximum absolute error 0.0010417 across 220 signals; its C/RTL cosim passed three actual signals but reports latency and interval NA. The FINN two-frame performance test and correctness tests use different stimuli.

| Path | LUT | FF | DSP | BRAM tiles | Post-synthesis WNS |
|---|---:|---:|---:|---:|---:|
| FINN | 1124 | 1707 | 3 | 2 | +5.823ns |
| hls4ml -> Vitis HLS | 5534 | 12979 | 16 | 9.5 | +6.436ns |

OOC synthesis, no placement/routing and no complete system. This is not an end-to-end speedup or a controlled statement about compiler intrinsic efficiency. FINN build to stitched IP and OOC synthesis took 1014.97s. hls4ml Vitis HLS C sim, synthesis, cosim and validation together took 341.30s, with separate OOC synthesis; steps differ and ran alongside other work. They are not agent development times.

## Vitis AI DPU

The same *floating-point* learned first-convolution weights were separately quantized by Vitis AI 3.5 to 8 bits; these are **not the same numeric graph** as FINN's 4-bit QONNX model. The compiler targeted DPUCZDX8G B4096/ZCU104 and reported one DPU subgraph out of three total device subgraphs. Vitis AI NNDCT CPU fake-quantized output vs float on 220 held-out inputs: max absolute error 0.005235, mean absolute error 0.0007214. This is not DPU execution or timing, and Vitis AI builds instructions for an existing shared DPU rather than per-model RTL. AMD's [PG338](https://docs.amd.com/r/en-US/pg338-dpu/IP-Facts) says this DPU provides no RTL simulation model or hw_emu. DPU latency, board resources for the chosen DPU configuration, CPU/DPU transfers and full-model latency remain unmeasured.

The commercial workload inventory and source links are [here](https://github.com/kimm240/hls4ml/blob/research/space-ip-inventory/benchmarks/space-ip/README.md). No upstream PR was sent. Full workspace and model/data remain under `/home/user/ai-toolchain-benchmark-20261208`; source scripts used here rely on that environment and are not a standalone release.
