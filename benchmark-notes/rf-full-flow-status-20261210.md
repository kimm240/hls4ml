# RF full-model workflow comparison: evidence snapshot

Target: ZCU104 `xczu7ev-ffvc1156-2-e`, 10 ns, Vivado/Vitis HLS 2024.2. Except where explicitly noted, implementations use the same small two-block RF ResNet QONNX integer graph and weights. These are out-of-context IP results; interfaces, transaction boundaries, simulation inputs and concurrent tool load differ. They do not measure end-to-end CPU-to-FPGA-to-CPU execution. Entries below report the highest directly demonstrated stage, not a claim that the full benchmark is complete.

| Route | Correctness evidence | FPGA cycles | Routed resources (LUT / FF / DSP / BRAM tiles / URAM) | Status |
|---|---|---:|---|---|
| Agent direct RTL | 220 inputs, 2,420 outputs match QONNX-derived reference | 198,656 compute only; excludes input writes and output reads | 7,893 / 326 / 4 / 0 / 0 | XSim and OOC route |
| Agent direct HLS, dynamic | 5 inputs, 55 outputs match QONNX | 252,353–252,378, AXI simulation model | 2,858 / 3,922 / 4 / 16.5 / 0 | C/RTL co-simulation and OOC route |
| Agent direct HLS, static | 5 inputs, 55 outputs match QONNX | 20,993–21,018, AXI simulation model | 5,845 / 6,196 / 72 / 29 / 0 | C/RTL co-simulation and OOC route |
| FINN | 3 inputs, 33 outputs match QONNX | 36,131, streamed single-frame test | 17,839 / 5,752 / 1 / 5 / 1 | stitched RTL simulation and OOC route |
| hls4ml experimental MultiThreshold path | 220 RF inputs and 32 synthetic inputs: 2,772/2,772 integer outputs match QONNX | not yet measured | not yet measured | full graph generated and C simulation; synthesis running |
| ScaleHLS experimental guard, classifier loops reordered | same 220 RF and 32 synthetic inputs: 2,772/2,772 integer outputs match reference | not yet measured | not yet measured | generated full model native C++; HLS and RTL simulation queued |
| Vitis AI DPU | separately quantized checkpoint, CPU fake-quant 44/220 on RF inputs; compiled graph has 3 DPU, 3 CPU and 1 USER partitions | unavailable | shared DPU separately synthesized; not a per-model resource result | xmodel compiled; no DPU execution |

The positive OOC WNS values and configuration details are in `CURRENT_COMPARISON.md`. QONNX and FP32 reference accuracy differ due to quantization; the 220 RadioML test signals were inspected during training and are not an untouched final test. The direct implementations, FINN and ScaleHLS test sets are not the same at RTL, so cycle rows cannot be treated as a controlled whole-system latency ranking. The DPU has different quantization and CPU fallback; its result is not directly comparable to fully offloaded RTL. Development times from an independent fresh specification to verified completion were not recorded for these implementations, and tool runtimes are not substitutes.

The ScaleHLS original classifier order with a narrower patch also passed native reference checks; its HLS/RTL/implementation queue is ahead of the guarded loop-interchanged version. Neither queued path has passed RTL or routing yet. Reordered-graph artifact hashes, test scripts and current-state notes are on the `bench/scalehls-perfection-stable-local-read` branch of the user's hls4ml fork.

## CPU baselines

For the same integer RF graph and weights, a native C++ implementation matched all 2,420 reference logits on 220 inputs. On a shared Ryzen 7 5700G, a single pinned CPU process measured 660 calls after warmup: median 0.195847 ms and p95 0.218525 ms, including Python ctypes call overhead and excluding preprocessing and transfer. The FP32 ONNX Runtime CPU network, a different numerical representation, measured median 0.017297 ms and p95 0.01865145 ms over 1,000 calls with one thread; its benchmark excludes preprocessing and transfer. These CPU wall times are not directly comparable to FPGA simulation cycles with different interfaces, and no board-level CPU/FPGA latency has been measured.
