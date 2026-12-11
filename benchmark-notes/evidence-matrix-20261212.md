# FPGA AI comparison: evidence matrix, 2026-12-12

This is a snapshot, not completion of the benchmark. Full development time is wall time from independently assigning a specification to verified implementation; historical runs below did not record it. Build time, inference time and agent development time are different measurements. The primary workspace is /home/user/ai-toolchain-benchmark-20261208 on the experiment PC. Linked local paths are relative to that workspace and are not necessarily present in this fork.

## Matched RF model, physical Arty Z7-20

Same quantized model and weights, 4,400 RadioML2016a frames: FINN, direct HLS, direct RTL and ARM agree with QONNX on all 48,400 integer scores. The integer model classified 1,260/4,400 correctly versus FP32 1,304/4,400; these frames come from the same dataset and do not establish generalization.

| Path | Evidence | LUT / FF / DSP / BRAM tiles | Median |
|---|---|---|---|
| FINN | physical FPGA | 18117 / 6343 / 1 / 9.5 | 1.6054 ms AXI, polling and read |
| Direct Vitis HLS | physical FPGA | 3733 / 3958 / 72 / 46.5 | 0.8933 ms AXI, polling and read |
| Direct RTL | physical FPGA | 8550 / 930 / 4 / 0 | 8.1065 ms AXI, polling and read |
| Cortex-A9 | physical CPU | N/A | 20.6854 ms model only |
| hls4ml | host C simulation, all 48400 scores match | not measured | FPGA latency not measured |
| ScaleHLS | clean-source experimental compiler generated native C++: 48400/48400 scores match FINN board on 4400 inputs; separate earlier HLS C simulation covers 55 scores | not measured | FPGA latency not measured |
| Vitis AI 1.3 DPU B512 | equivalent Conv2D model compiled, CPU partitions and different quantization | not measured | no DPU execution |\n| Allo experimental | related FP32 Conv2D model with square-pooling and expanded dense weights; LLVM 220/220 top-1 matches its PyTorch reference; HLS C++ generated | not measured | no FPGA latency |

The FPGA resource counts are whole routed systems; architectures, buffering and interfaces differ. CPU and FPGA measurements have different boundaries and CPU cache conditions, so do not treat their ratio as a controlled speedup. See [the board evidence](https://github.com/kimm240/finn/blob/bench/finn-axi-stream-bridge/benchmark-notes/finn-axi-stream-bridge/real-integration/fresh4400/arm-cpu/final-4400-results.md) and remote `rf/RF_FULL_MODEL_LIVE_SNAPSHOT.md`. The earlier `RF_MATCHED_TARGET_REPORT.md` describes a **different 32-bit fixed-point experiment**, not these board results.

## Vision models

| Workload and path | Functional evidence | Implementation and timing limits |
|---|---|---|
| YOLOv5n FP32 vs hls4ml | 96 COCO128 training-subset images with CPU decode/NMS: mAP50 0.5587249 vs 0.5585732, same original weights | hls4ml host C simulation, not FPGA RTL, synthesis or inference latency; not held-out evaluation |
| ResNet-50 W6/A8 FINN | On 32 inputs, generic FINN hardware graph and pre-hardware graph match all 32000 scores on CPU; top-1 matches Brevitas on 32/32 | CPU execution of graph, not RTL or device accuracy. End weights W8. |
| ResNet-50 W4/A8 FINN | 32000/32000 scores match pre-hardware graph on CPU; Brevitas top-1 matches on 31/32 | Same limitations; one top-1 mismatch does not prove a compiler bug |
| Older one-image-calibrated ResNet-50 FINN | 125 standalone HLS IP reports completed, 75 RTL operators separate | Sum of individual HLS reports: 533279 LUT, 458252 FF, 185 DSP, 4132 BRAM18. Not whole design resource use, route, FPGA fit or latency. |
| Vitis AI DPU | Model compiled with CPU partitions; separate DPU IP out-of-context synthesis | No demonstrated matching end-to-end DPU inference or model latency |

Sources: remote `yolo/yolov5n_raw_heads_hls4ml_20261211/lut8192_same96_eval/result_96_audited.json`, `resnet50_comparison/finn/mixedpc_32_hardware_cpu_validation_20261211/{w4,w6}_result.json`, `resnet50_comparison/finn/realcal_hls_ip_snapshot_125_20261212/result.json`, and `CURRENT_COMPARISON.md`. The full YOLO host C simulation wrapper took 13633.72 seconds under shared load; this is not hardware inference latency.

## Work in progress and missing measurements

The older FINN ResNet-50 design completed Vivado IP stitching with 125 HLS IPs, 75 RTL operators and 305 stream adapters (1805.02 s). Whole-partition RTL simulation compilation is running; no correctness, physical fit, timing or performance is established. FIFO depth is unverified, CPU transpose is outside the partition and analytical BRAM demand exceeds the target. The Allo square-pool RF trial completed as above. An external-weight single-node HLS synthesis completed, but RTL simulation failed on a missing XSim runtime library; a corrected retry is queued.

ScaleHLS was rebuilt from base commit b69f334c9c122fad3759fcf388d3f039689b6fc0 and an experimental combined patch (SHA-256 f093c03aa4ca346cc93d6506a5ca85df62111eb2063881c4de9ca4b8bf7ad709). Its RF optimizer took 121.95 s and native C++ compilation 24.32 s on a shared host, excluding frontend preparation. Its generated native binary matched all 48400 scores from the physical FINN board on 4400 inputs. This is native C++, not ScaleHLS-generated RTL or FPGA execution. The experimental optimizer rejects an existing upstream loop-perfection test, so the combined changes are not established as an upstream-ready fix. Remote evidence: `timing/scalehls_clean_source_rf_queue_20261211.json`, `rf/scalehls_clean_source_fresh4400_20261211/result.json`, `rf/scalehls_existing_perfection_test_20261211/result.json`.\n\nFor the original RF Conv1d, Allo reported unsupported operations. A related square-pooling/expanded-dense FP32 rewrite passed Allo LLVM 220/220 top-1 against PyTorch (max absolute logit difference 5.24521e-6) and generated HLS C++; no HLS synthesis or hardware result yet. An experimental direct rectangular-pooling patch failed initial focused tests due to missing schedule registration; fixed tests are queued. ScaleHLS and Allo observations must not be presented as complete full-model FPGA comparisons.

Full agent development time was not independently timed for these historical paths. Record future starts at specification delivery and stop only when the agreed correctness gate passes; preserve build, synthesis and route elapsed times separately, along with model/weights hashes, precision, target, test inputs, timing boundaries and logs. Comparisons must explicitly identify CPU partitions and changed model representations.
