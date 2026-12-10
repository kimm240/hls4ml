# RF integer graph: comparison status

Target: ZCU104 `xczu7ev-ffvc1156-2-e`, requested clock period 10 ns. FINN, the direct-HLS and direct-RTL rows use the same quantized RF ResNet graph and weights. The hls4ml row uses the numerically checked channels-last rewrite of that graph and an experimental MultiThreshold extension. These rows do not have equivalent host interfaces, so cycles are not end-to-end CPU-to-FPGA latency. FINN streams data; direct HLS uses AXI memory; direct RTL is a local-interface implementation. Synthesis and routed out-of-context numbers do not include an integrated CPU/AXI system.

| Route | Functional evidence | Compute cycles / transaction | Routed LUT | FF | DSP | BRAM tiles | Status |
|---|---|---:|---:|---:|---:|---:|---|
| FINN | RTL sim, 3 inputs match | 36,131 | 17,839 | 5,752 | 1 | 5 | OOC routed |
| Agent direct HLS, dynamic loops | RTL co-sim, 5 inputs / 55 outputs match | 252,353–252,378 | 2,858 | 3,922 | 4 | 16.5 | OOC routed |
| Agent direct HLS, static loop bounds | RTL co-sim, 5 inputs / 55 outputs match | 20,993–21,018 | 5,845 | 6,196 | 72 | 29 | OOC routed |
| Agent direct RTL | RTL sim, 220 inputs / 2,420 outputs match | 198,656 compute only | 7,893 | 326 | 4 | 0 | OOC routed; excludes writes/reads |
| hls4ml + experimental MultiThreshold | C sim, 220 inputs / 2,420 outputs match | Not yet available | — | — | — | — | Full-model HLS synthesis running; RTL not yet validated |
| Vitis AI DPU | 3 DPU + 3 CPU + 1 user partitions; separate quantization | Not available | 52,343 | — | 710 | 255 | Shared DPU OOC synthesis, not a per-model resource figure |

FINN additionally reports one URAM. The other routed implementations have their own datapaths and memory organizations, so resource figures cannot be interpreted independently of interface and throughput. Direct RTL compute count excludes 256 input writes and 11 output reads. DPU resources are the shared programmable DPU footprint and cannot be compared as the cost of one particular model. No row includes CPU pre/postprocessing, transfers, integrated PS/PL routing or a measured board runtime. The out-of-context implementation reports include an HD.CLK_SRC warning; timing and resource conclusions are not a system signoff.

The 220-vector hls4ml result is native Vitis HLS C simulation against QONNX-derived reference outputs, not RTL simulation and not a dataset-accuracy claim. Full synthesis and queued five-input co-simulation are running in the remote workspace `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_integer8_finn_matched_20261210/multithreshold_full_synth/`. See `synth.log` and `cosim_queued_result.json` for authoritative status.

Development-time scope: for the two direct implementations, recorded local intervention through the first five-input RTL pass took 229 seconds for HLS and 147 seconds for RTL. These are not independent fresh-agent measurements: both used prior project context and existing fixtures and excluded model training and quantization. They should not be used to claim a general productivity advantage. A comparable development-time measurement for the other rows has not been established.
