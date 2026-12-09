# RF ResNet: FINN and Vitis AI DPU on ZCU104

Date: 2026-12-09. Status: **incomplete comparison**. Full RF model failed FINN conversion; hardware resources for that full model were not obtained. No FINN-vs-DPU total resource ratio or performance claim is justified.

## Workload
- Existing `rf/small_rf_resnet.onnx`; SHA256 `adb89c26467e1909d609dd0385c51b2634572a16574f1f23d69e0c7079ac924c`. Input: 2 x 128 RF samples. Head convolution, two residual blocks, mean pooling, 11-way FC.
- Target part: `xczu7ev-ffvc1156-2-e` (ZCU104). Vitis AI compilation of the full model used DPUCZDX8G B4096 target and produced three DPU, three CPU and one user subgraph. CPU subgraphs include residual elementwise adds and mean; this is not complete DPU execution.

## Results
| Item | FINN full model | Vitis AI DPU hardware |
|---|---|---|
| Status | hardware conversion failed | Vivado 2024.2 OOC synthesis complete |
| LUT | unavailable | 52,343 |
| FF | unavailable | 99,199 |
| DSP | unavailable | 710 |
| BRAM (36k tile) | unavailable | 255 |
| URAM | unavailable | 0 |
| Measured synth_design time | unavailable | 166 s |

The DPU numbers are for a shared, programmable DPUCZDX8G RTL kernel alone, **not** per-model hardware or whole CPU+FPGA system. No placement, routing, timing closure, board execution, runtime compatibility, or end-to-end latency was verified. `utilization.rpt` reports no black boxes. The vendor B4096 RTL settings use `URAM_DISABLE` even though the config comments recommend URAM for ZCU104. Vendor RTL from Vitis AI v3.0 reference with DPU IP v4.1 was synthesized with Vivado 2024.2; this version pairing and the xmodel/bitstream fingerprint have not been validated on hardware. The synthesis process reported 14,230 warnings (with repeated messages suppressed) and no critical warnings or errors; inspect the log rather than treating this as signoff.

Reference PG338 states no RTL simulation model is provided: https://docs.amd.com/r/en-US/pg338-dpu/IP-Facts

## Quantization and functional checks
On 220 held-out RF samples, FP32 predictions were correct on 63; existing Vitis AI INT8 fake quantization was correct on 44 and agreed with FP32 top-1 on 117. The uncalibrated Brevitas 4-bit full model was correct on 20 and agreed with FP32 on 57. A separate naive 8-bit Brevitas variant was correct on 26 and agreed on 67; it was not built into hardware. On three inputs, exported 4-bit QONNX and Brevitas functional outputs matched exactly. These functional tests do not establish FPGA execution. Because accuracy and precision differ, these are not accuracy-matched comparisons.

## FINN conversion diagnosis
`rf/finn/run_quant.log` fails with `Non-contiguous dataflow block`: unconverted operations include Im2Col/MatMul around residual paths, ReduceMean and final MatMul. After streamline, floating-point scale multiplications remain on branches feeding the residual blocks, preventing integer-only hardware lowering. The model input Unsqueeze is also left outside the hardware block. Correct residual-scale handling and integer mean pooling / FC lowering need implementation and numerical verification; assigning integer types to floating-point tensors without mathematical conversion would be incorrect. The earlier synthesized FINN first convolution is only one layer and is not a full-model estimate.

## Reproduction artifacts on remote PC
- Model and FINN build: `/home/user/ai-toolchain-benchmark-20261208/rf/finn/`
- DPU synthesis: `/home/user/ai-toolchain-benchmark-20261208/rf/dpu_synthesis/dpu_ooc.tcl`
- DPU config, reports, checkpoint, logs: `/home/user/ai-toolchain-benchmark-20261208/rf/dpu_synthesis/b4096_ooc/`
- Vitis AI partitions: `/home/user/ai-toolchain-benchmark-20261208/rf/vitis_ai/partition_analysis.json`
- Brevitas accuracy script and JSON: `/home/user/ai-toolchain-benchmark-20261208/rf/finn/full_quant_accuracy.py` and `full_quant_accuracy.json`.
