
## Small RF ResNet complete-model routes on ZCU104: matched device, different numeric designs

Same learned FP32 source model `adb89c26467e1909d609dd0385c51b2634572a16574f1f23d69e0c7079ac924c`,
input 2x128, two residual blocks, 11 output classes; all target
xczu7ev-ffvc1156-2-e. Configurations, numeric precision, target clock,
interfaces, test stimuli and measurement stage differ as shown. This is not
an equal-system or accuracy-matched speed ranking. Development time was not
measured for any whole-model route.

| Route | Numeric and model coverage | Functional evidence | RTL/cosim latency | Resource evidence |
| --- | --- | --- | --- | --- |
| Direct Vitis HLS | 32-bit fixed, full model; AXI memory | C results agreed with FP32 top-1 on 219/220 held-out signals; RTL co-sim passed | 158,728 cycles, one transaction, 16 ns target | OOC synthesis LUT 3,918, FF 5,572, DSP 8, BRAM tiles 4.5 |
| hls4ml + Vitis HLS | 32-bit fixed, full model; streaming with internal weights and model-specific ONNX rewrite | C results agreed with FP32 top-1 on 219/220 held-out signals; RTL co-sim passed | reported NA; 16 ns target | OOC synthesis LUT 21,656, FF 31,895, DSP 12, BRAM tiles 12 |
| FINN | model-specific INT8 quantization and residual/mean lowering, full model; host quantization outside IP | integer QONNX 61/220 correct vs FP32 63/220; all 11 RTL outputs matched on 3 held-out signals | 36,131 cycles for one frame, 10 ns target; excludes host work | OOC synthesis LUT 18,542, FF 6,356, DSP 1, BRAM tiles 5, URAM 1; after route LUT 17,839, FF 5,752 |
| Vitis AI DPU | separate INT8 quantization, 3 DPU + 3 CPU + 1 user partitions; DPU plus CPU | CPU fake quant 44/220 correct; no DPU inference validated | unknown | shared B4096 DPU OOC synthesis LUT 52,343, FF 99,199, DSP 710, BRAM tiles 255; not model-specific and PS/CPU excluded |
| Direct RTL / ScaleHLS | Full model not implemented in these paths | unavailable | unavailable | unavailable |

One direct HLS sample and hls4ml co-sim tests do not establish bitwise
agreement across 220 samples. FINN route is model-specific and its model
quantization differs from the other rows; resource and timing reports are
out-of-context and omit complete CPU/AXI integration. The DPU xmodel/hardware
fingerprint, board runtime and latency have not been verified. Full source and
reports: RF_MATCHED_TARGET_REPORT.md, rf/FINN_DPU_FULL_MODEL_REPORT.md, and
upstream/hls4ml-worktrees/zcu104/benchmarks/zcu104-comparison/README.md.
