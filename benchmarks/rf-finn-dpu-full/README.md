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

## Follow-up: full 8-bit model conversion (2026-12-09)

A model-specific integer lowering script `build_rf_integer8.py` was added; this is not a general FINN ResNet compiler pass. It uses the original FP32 trained weights, quantizes weights and activations to 8 bits, aligns scales on residual paths using thresholds, and combines mean pooling with the final FC weight matrix. Quantization clips and rounds intermediate values and therefore is not bit-equivalent to the FP32 network. Host input quantization and output dequantization remain outside the synthesized core. The weight repetition used for combining mean and FC changes hardware cost relative to a dedicated pooling implementation.

- Held-out functional accuracy: 61/220 (FP32: 63/220); predictions agree with FP32 on 180/220. The Vitis AI quantized model previously measured 44/220 and 117/220 agreement. These are different quantization schemes, not identical integer models.
- FINN streamlining preserves every output value for all 220 held-out inputs. An independently constructed PyTorch integer computation matched 10 samples exactly.
- FINN auto FIFO sizing successfully ran its XSim sizing simulation. FIFO depths reach 2310 entries; using depth two everywhere is not a validated configuration.
- Stitched RTL simulated 3 held-out inputs; all 11 integer outputs matched the QONNX integer reference exactly. A single-frame simulation reported 36,131 cycles, including the simulator's transaction accounting; 10 ns clock translates to 361.31 microseconds as a nominal calculation, subject to physical timing closure. This excludes host quantization and transfer.
- Auto-FIFO Vivado OOC synthesis / placement / routing is still underway at the time of this update. Do not treat the value as an end-to-end benchmark or assert implementation success before examining its final logs and reports.

Artifacts: `rf/finn/rf_integer8_full.onnx`, `rf/finn/rf_integer8_accuracy.json`, `rf/finn/check_integer8_streamline_all.log`, `rf/finn/check_rf_rtl3.log`, `rf/finn/check_rf_rtl_cycles.log`, and `rf/finn/fast_rf_synth.log` under `/home/user/ai-toolchain-benchmark-20261208`. The generated model and weights remain on the workstation.

## Completed synthesis and routed results

8-bit FINN auto-sized FIFO model; ZCU104 `xczu7ev-ffvc1156-2-e`, Vivado 2024.2, 10 ns clock target. The linked synthesized checkpoint includes all child IPs and the report contains no black boxes; the unlinked wrapper-only report incorrectly shows zero and must not be used.

| Resource | FINN linked synthesis | FINN after route | B4096 DPU synthesis |
|---|---:|---:|---:|
| LUT | 18,542 | 17,839 | 52,343 |
| FF | 6,356 | 5,752 | 99,199 |
| DSP | 1 | 1 | 710 |
| BRAM tiles | 5 | 5 | 255 |
| URAM | 1 | 1 | 0 |

The FINN results are the quantized model-specific accelerator, while the DPU figures are a reusable processor with residual and mean operations on the CPU. DPU xmodel/hardware fingerprint and live execution are unverified. RTL simulation: three inputs matched bit-exactly; one frame 36,131 cycles. FINN route WNS +4.499 ns at 10 ns target; this OOC result excludes PS, AXI infrastructure and CPU-side transformations. Vitis AI runtime latency and DPU post-route timing were not measured. Do not compare the FINN post-route column to DPU synthesis as if they were the same tool stage.

Warnings: Vivado BD 41-759 reports unconnected set-selector valid pins on MVAU memory streams and thresholding units. Generated RTL documents these as ignored for SETS=1, which this build uses; they are tied to zero. Other warnings and full hardware behavior remain subject to review. This is not hardware sign-off.

Artifacts: `finn_build_integer8_fast/vivado_stitch_proj__8yfv0it/linked_synthesis_utilization.rpt`, `ooc_utilization.rpt`, `ooc_timing.rpt`; `rf/finn/output_integer8_fast/report/ooc_synth_and_timing.json`. `FAST_SECONDS` covers a separate stitched synthesis-and-route stage using previously generated IPs; it is not the complete development or model compilation time.
