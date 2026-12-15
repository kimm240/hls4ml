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

## Satellite vision and additional RF model

### EuroSAT ResNet-18: same checkpoint, 200 held-out samples

The 200 class-balanced test images are distinct from the 100 calibration images, but this stratified subset is not a full-dataset generalization measurement. The rows use different quantization schemes; the fake-quant rows execute on a CPU.

| Path | Correct / 200 | Evidence and limits |
|---|---:|---|
| FP32 ONNX CPU | 190 | CPU inference |
| Brevitas per-tensor W8 fake quant | 155 | CPU fake quant; FINN estimate, no full RTL result |
| Brevitas per-channel W8 fake quant | 190 | CPU fake quant; FINN low-PE analytical estimate exceeds target BRAM, no full RTL result |
| Vitis AI fake quant | 176 | CPU fake quant; compiled xmodel has DPU and CPU partitions, no DPU inference |
| hls4ml | no 200-image result | 3-image diagnostics, precision and pooling modifications differ; no full FPGA result |
| Direct HLS, RTL, ScaleHLS | not measured | full-model route not demonstrated |

Source: remote `models/eurosat_resnet18/ACCURACY_COMPARISON.md`, `models/eurosat_resnet18/dataset_evaluation.json` and `CURRENT_COMPARISON.md`. These rows do not establish CPU versus FPGA timing.

### RadioML VGG10: FINN ZCU104

A different VGG10 model's FINN out-of-context implementation reported 27,300 LUT, 26,661 FF, 6 DSP, 19 RAMB36 + 5 RAMB18 and 1 URAM after route. WNS was +3.559 ns under the internal 10 ns constraint; OOC external port timing and board operation are unverified. One synthetic input produced 1,655,970 RTL simulation cycles, nominally 16.5597 ms at 100 MHz, excluding CPU/transfer time. This timing is for that sample and design and is not a steady-state throughput measurement.

Three public IQ-like inputs with provisional scaling and uncertain provenance matched QONNX output classes 3/3; full logits and labeled dataset accuracy were not established. This is distinct from the small RF ResNet's physical-board results. Remote sources: `radioml_vgg10/finn_4d_public_iq3_rtlsim_20261211/result.json`, `radioml_vgg10/ooc_synth/` and `CURRENT_COMPARISON.md`.

## Work in progress and missing measurements

The older FINN ResNet-50 design completed Vivado IP stitching with 125 HLS IPs, 75 RTL operators and 305 stream adapters (1805.02 s). Whole-partition RTL simulation compilation is running; no correctness, physical fit, timing or performance is established. FIFO depth is unverified, CPU transpose is outside the partition and analytical BRAM demand exceeds the target. The Allo square-pool RF trial completed as above. An external-weight single-node retry passed RTL on one spatial position (64/64 scores, 4104 cycles); it directly streams weights and does not cover DDR, AXI, the complete graph or system latency.

ScaleHLS was rebuilt from base commit b69f334c9c122fad3759fcf388d3f039689b6fc0 and an experimental combined patch (SHA-256 f093c03aa4ca346cc93d6506a5ca85df62111eb2063881c4de9ca4b8bf7ad709). Its RF optimizer took 121.95 s and native C++ compilation 24.32 s on a shared host, excluding frontend preparation. Its generated native binary matched all 48400 scores from the physical FINN board on 4400 inputs. This is native C++, not ScaleHLS-generated RTL or FPGA execution. The experimental optimizer rejects an existing upstream loop-perfection test, so the combined changes are not established as an upstream-ready fix. Remote evidence: `timing/scalehls_clean_source_rf_queue_20261211.json`, `rf/scalehls_clean_source_fresh4400_20261211/result.json`, `rf/scalehls_existing_perfection_test_20261211/result.json`.\n\nFor the original RF Conv1d, Allo reported unsupported operations. A related square-pooling/expanded-dense FP32 rewrite passed Allo LLVM 220/220 top-1 against PyTorch (max absolute logit difference 5.24521e-6) and generated HLS C++; no HLS synthesis or hardware result yet. An experimental direct rectangular-pooling patch initially failed because of missing schedule registration; after correction, eight focused tests passed and the FP32 Conv2D RF model matched PyTorch top-1 on 220/220 inputs (maximum logit difference 6.67572e-6), with HLS C++ generated. It is not a bit-identical integer-board model and has no complete HLS/RTL result yet. ScaleHLS and Allo observations must not be presented as complete full-model FPGA comparisons.

Full agent development time was not independently timed for these historical paths. Record future starts at specification delivery and stop only when the agreed correctness gate passes; preserve build, synthesis and route elapsed times separately, along with model/weights hashes, precision, target, test inputs, timing boundaries and logs. Comparisons must explicitly identify CPU partitions and changed model representations.

## Update 2026-12-14: Allo-generated RF model, directive-adjusted HLS

The related FP32 square-pooling RF model was generated with Allo and then agent-modified in five outer-loop pipeline directives. Vitis HLS 2024.2 for `xc7z020clg400-1`, requested 40 ns, completed HLS synthesis and IP packaging in 85.00 s on a shared host. Pre-route estimates: 42,227 LUT, 80,817 FF, 68 DSP, 133 BRAM18; these are not routed resource counts.

C simulation on 220 held-out inputs matched PyTorch top-1 220/220 (max absolute score error 7.62939453e-6). Separately, XSim C/RTL co-simulation passed 33 scores across three inputs at 1e-4 absolute tolerance. It reported 19,064 cycles per transaction, nominally 0.76256 ms at 40 ns, excluding system transfer and CPU work; the co-simulation job itself took 315.04 s wall time. A subsequent out-of-context IP implementation completed and met the internal requested clock; system fit and timing remain unverified. This FP32 rewrite and its agent-modified scheduling are not bit-identical to the integer RF model used in the physical-board rows above; the two are not a controlled performance comparison. Independent agent development time is unmeasured. See the [experiment and patch](https://github.com/kimm240/hls4ml/tree/bench/allo-rf-outer-pipeline-20261214/benchmark-notes/experiments/allo-rf-outer-pipeline-20261214).

## Update 2026-12-14: same FP32 RF model on host CPU

On the shared AMD Ryzen 7 5700G host, PyTorch 2.14.1 single-threaded CPU execution of the same FP32 square-pool model and 220 inputs matched the saved PyTorch reference on all output scores. After 20 warmups, 1,100 forward calls yielded median 0.132985 ms and p05–p95 0.1224895–0.1482695 ms; the timer includes PyTorch forward dispatch but excludes input loading, tensor creation and preprocessing. On this same 220-label subset the reference and matching C-simulation top-1 accuracy was 63/220. This is not a generalization result.

The host CPU is not the target board ARM, and the HLS 19,064-cycle result above is an RTL core simulation at a requested 40 ns clock later met by out-of-context IP implementation; its timing excludes transfers and CPU overhead. The two figures therefore do not provide a controlled end-to-end speedup. The full 220-input RTL co-simulation is a separate pending experiment. [Benchmark script and scope](https://github.com/kimm240/hls4ml/tree/bench/allo-rf-outer-pipeline-20261214/benchmark-notes/experiments/allo-rf-outer-pipeline-20261214).

## Update 2026-12-14: routed Allo RF IP

The directive-adjusted FP32 RF HLS IP completed out-of-context implementation for xc7z020 in **616.33 s** wall time, separate from 85.00 s HLS synthesis and 315.04 s three-input C/RTL co-simulation. The implementation report lists **24,798 LUT, 26,832 FF, 68 DSP, and 66.5 BRAM tiles** (66 RAMB36 + 1 RAMB18); these are IP-only counts, unlike the complete FPGA systems in the matched integer RF table. Internal WNS was **+13.369 ns** at the requested 40 ns period, post-route critical period 26.631 ns, and no nets were unrouted. Out-of-context interface timing is incomplete and no AXI/CPU system or board execution is established. The three-input RTL simulation's 19,064 cycles correspond to 0.76256 ms at the requested clock; the separate 220-input RTL co-simulation is still running. The FP32 model differs from the board's integer model. [Detailed experiment](https://github.com/kimm240/hls4ml/tree/bench/allo-rf-outer-pipeline-20261214/benchmark-notes/experiments/allo-rf-outer-pipeline-20261214).

## Update 2026-12-14: same-weight FP32 RF hls4ml host simulation

After agent-assisted ONNX shape/layout/Gemm transformations and two locally tested hls4ml fixes, the Vitis-backend hls4ml generated C++ ran the same FP32 model and 220 inputs as the Allo CPU experiment. Its top-1 matched Allo LLVM and original ONNX on 220/220 inputs; maximum absolute score difference was 5.7220458984375e-6 in each comparison. PyTorch, ONNX, Allo LLVM and hls4ml host simulation each scored 63/220 against labels in this subset. These are host results, not hls4ml RTL or FPGA execution.

The hls4ml synthesis targets the same xc7z020 and 40 ns as the Allo IP and is running; no synthesized resources or latency are available yet. Graph transformations and fixes mean this is an agent-assisted flow; the original raw ONNX failed unmodified conversion. The FP32 model still differs from the integer-board model. [Reproduction and failure analysis](https://github.com/kimm240/hls4ml/tree/bench/rf-fp32-hls4ml-integration-20261214/benchmark-notes/experiments/rf-fp32-hls4ml-20261214).

## Update 2026-12-14: automated AveragePool layout candidate

An experimental QONNX channels-last AveragePool implementation eliminated the manual pool transpose step on the same FP32 RF model. Six focused tests passed versus three baseline failures, and an existing residual regression passed. The automatically transformed model and the hls4ml host C++ each matched ONNX top-1 on 220/220 inputs; the automatic and manual-path host C++ outputs matched bitwise across 2,420 scores. Generated source hashes differed and neither path's HLS synthesis result establishes an FPGA result for the other. Other adaptations and hls4ml fixes remain required. The [QONNX patch archive](https://github.com/kimm240/hls4ml/tree/bench/qonnx-averagepool-evidence-20261214/benchmark-notes/experiments/qonnx-averagepool-20261214) is in the hls4ml fork because a QONNX fork was not accessible; no PR was opened.

## Update 2026-12-14: scripted FP32 RF ONNX → hls4ml host flow

A single experimental script processed the original fixed-shape FP32 RF ONNX through QONNX transforms and patched hls4ml into native C++, then matched ONNX top-1 on 220/220 inputs. On a separate 4,400-input same-corpus subset, the generated host C++ matched ONNX top-1 4,400/4,400 with max absolute score error 9.059906005859375e-6; both matched 1,304/4,400 labels. This is host simulation, not FPGA or RTL execution.

The flow requires three candidate hls4ml fixes, an experimental QONNX AveragePool patch and explicit scripted graph transformations; the script was agent-developed and handles this fixed model shape, so the result is not a general or unmodified compiler-only ONNX-to-FPGA route. Its generated source differs from the manual-layout hls4ml project currently being synthesized. It also uses an FP32 representation different from the integer RF board models. [Details and reproducibility](https://github.com/kimm240/hls4ml/tree/bench/rf-auto-compiler-pipeline-20261214/benchmark-notes/experiments/rf-auto-compiler-pipeline-20261214).

### FP32 RF stream integration (2026-12-14)

Agent-adapted ONNX and three candidate hls4ml fixes generated io_stream C++ matching ONNX top-1 for 220/220 inputs (maximum score error 3.814697265625e-6); matched-three stream testbench passed 33 host output checks against the Allo inputs and reference. The stream implementation later completed HLS synthesis and three-input RTL co-simulation; see the measured result below. The generated AXI-stream interfaces are not a complete CPU/FPGA system. FP32 weights/model differ from the integer board model. [Scripts and limitations](https://github.com/kimm240/hls4ml/tree/bench/rf-stream-integration-20261214/benchmark-notes/experiments/rf-stream-integration-20261214).

### Matched FP32 RF CPU host timing (2026-12-14)

Same weights and 220 inputs, batch 1 and single-thread, 10 warmups, on a shared x86 host: ONNX Runtime median 0.027342 ms (p95 0.034628), hls4ml parallel C++ 0.066896 ms (p95 0.075216), hls4ml stream C++ 0.106186 ms (p95 0.115133); top-1 matches 220/220. Python/API and bridge overhead differ, preprocessing/layout conversion excluded, concurrent FPGA work affects scheduling. These are CPU host results, not FPGA latency; FP32 model differs from integer board model. [Code and data](https://github.com/kimm240/hls4ml/tree/bench/rf-stream-integration-20261214/benchmark-notes/experiments/rf-stream-integration-20261214).

### Vitis resource Conv2D large reuse candidate (2026-12-14)

The same adapted FP32 RF graph with resource strategy requested reuse 64; actual Conv2D reuse became 48, and unpatched C simulation mismatched (9/220 top-1, extremely large scores). Layer tracing found the first Conv2D mismatch; its resource kernel may index past the input window when reuse exceeds input width. A candidate indexing fix passed five small float cases (baseline 2 pass/3 fail, candidate 5 pass) and the full 220-input host C simulation matched ONNX top-1 220/220 (max score error 5.7220458984375e-6). Host C only, model also needs other candidate fixes; no RTL, HLS resource, or timing evidence yet. Candidate resource synthesis queued behind previous stream synthesis. [Patch and test](https://github.com/kimm240/hls4ml/tree/fix/vitis-resource-conv-large-reuse-20261214/benchmark-notes/vitis-resource-conv-large-reuse-20261214).

Standalone candidate Conv2D smoke (not full model): Vitis HLS 2024.2 on xc7z020 synthesized the 6-input/8-output FP32 reuse-48 case and XSim co-simulation passed three inputs / 24 scores; measured RTL latency 82–83 cycles. HLS estimates LUT 1579, FF 1667, DSP 5, BRAM18 0, and period 50.698 ns against 40 ns target; no physical timing proof. Wall times C sim 13.17 s, synthesis with IP export 46.80 s, co-sim 57.51 s, on a shared host. [Evidence](https://github.com/kimm240/hls4ml/tree/fix/vitis-resource-conv-large-reuse-20261214/benchmark-notes/vitis-resource-conv-large-reuse-20261214/rtl_smoke).

AddressSanitizer independently confirmed the unpatched resource Conv2D stack-buffer-overflow for NI=6, NO=8, RF=12. Candidate passed the original five cases plus 12 deterministic multi-pixel float and fixed-point direct-kernel cases under AddressSanitizer; the reproducer was rerun successfully. This extends host correctness only, not full-model RTL or synthesis proof. [Tests](https://github.com/kimm240/hls4ml/tree/fix/vitis-resource-conv-large-reuse-20261214/benchmark-notes/vitis-resource-conv-large-reuse-20261214).

### FP32 RF stream full-model HLS and RTL (2026-12-14)

On xc7z020-clg400-1 at requested 40 ns, stream HLS synthesis took 296.72 s wall time and estimated LUT 515,379 / 53,200, FF 238,048 / 106,400, DSP 650 / 220, and BRAM18 576 / 280; estimated clock period 27.136 ns. Three-input XSim co-simulation passed 33 scores at tolerance 1e-4 in 2,553.21 s. The RTL report gives latency and interval as NA; HLS estimates 9,120 and 8,840 cycles respectively. Resource estimates exceed the device, and FPGA implementation, end-to-end latency and board fit are unproven. The parallel integration run instead failed during RTL generation with an out-of-memory exception after 4,553.23 s. The FP32 graph uses agent adaptations and differs from the integer board model; shared-host elapsed times are not agent development time. [Reports and scope](https://github.com/kimm240/hls4ml/blob/bench/rf-stream-integration-20261214/benchmark-notes/experiments/rf-stream-hls-rtl-results-20261214.md).

### SmallCloudNet / BeaverCube cloud segmentation: eight exploratory labeled patches

Same eight 32×32 CloudSEN12-derived ROIs and model weights, 8,192 labeled pixels. FP32 CPU: 79.49% pixel accuracy / 41.03% mean IoU; hls4ml fixed<16,6> host C simulation: 76.83% / 39.12%; hls4ml manually partially widened fixed<24,6> host C simulation: 79.47% / 40.93%; FINN synthetic-calibrated fake-quant CPU graph: 79.83% / 40.93%. These are host-only results, not FPGA execution. Different precisions and calibration, approximate preprocessing, unknown training overlap, only eight patches and 6,407/8,192 pixels from one class limit interpretation. Mean IoU includes classes with nonzero union. [Per-path comparison and limitations](https://github.com/kimm240/hls4ml/blob/bench/smallcloud-memory-architecture/benchmark-notes/smallcloud-zynq25/real8-allprecisions-labeled.md). The older whole-model SmallCloudNet HLS job has no terminal report and its process is missing; a guarded separate synthesis retry is queued, not completed. [Retry details](https://github.com/kimm240/hls4ml/blob/bench/smallcloud-memory-architecture/benchmark-notes/experiments/smallcloud-zynq25-retry-20261214.md).

### Same integer RF board systems: build times and measurement scope

These are the existing three whole routed PS/AXI/accelerator systems for the same integer RF model on Arty Z7-20, with 220 matched board inputs in the timing/source snapshot. Later runs compared 4,400 board inputs across the three systems; do not treat the 220-run build times as repeated or independently controlled measurements.

| Path | Vivado synthesis wall time | Implementation through bitstream wall time | Agent development time |
|---|---:|---:|---|
| FINN | 212.103 s | 146.431 s | not recorded |
| Direct Vitis HLS | 266.722 s | 113.448 s | not recorded |
| Direct RTL | 277.574 s | 120.051 s | not recorded |

Synthesis and implementation were separate commands on a shared host under different loads, and exclude model creation and previous HLS/RTL generation. Implementation time includes bitstream generation; these are not development times or comprehensive build totals. Whole-system LUT/FF/DSP/BRAM include infrastructure; architectures and buffering differ. Board nominal CPU/AXI timings include transfers and polling, exclude JTAG and pre/postprocessing; 650 MHz CPU and 25 MHz FPGA clocks and PMU were not independently calibrated, and caches/MMU were off. Remote source: `rf/same_board_three_path_system_summary_20261211.json`; see also [board comparison](https://github.com/kimm240/finn/blob/bench/finn-axi-stream-bridge/benchmark-notes/finn-axi-stream-bridge/real-integration/fresh4400/arm-cpu/final-4400-results.md). None of these times establishes hls4ml or DPU FPGA performance.

### Matched integer RF hls4ml synthesis copy: fresh host C simulation

A separately compiled copy of the queued static-transpose hls4ml integer RF firmware matched the existing QONNX fixture exactly on 2,420/2,420 scores for 220 inputs, 62.68 s shared-host wall time including tool startup and compilation. The firmware files matched the queued synthesis copy after the run. This is host HLS C simulation, not RTL or board inference. The generated Tcl catches an unsupported Vitis HLS 2024.2 `config_array_partition -maximum_size` option; C simulation still passed, but the intended partition setting was not established and must be checked in synthesis. [Run and limitations](https://github.com/kimm240/hls4ml/blob/bench/onnx-multithreshold-extension/benchmark-notes/experiments/rf-static-integer-recheck220-20261214.md).

The queued integer RF copy's Vitis build Tcl was later corrected to omit the caught unsupported option, without replacement; the old maximum-size behavior is not implemented. A separate C-simulation run with the corrected Tcl again matched 2,420/2,420 scores and no longer logged that option error. Full-model synthesis and RTL results remain pending. [Details](https://github.com/kimm240/hls4ml/blob/bench/onnx-multithreshold-extension/benchmark-notes/experiments/rf-static-integer-recheck220-20261214.md).


### RF DPU ISA1 B4096: compiled graph and separate IP synthesis audit

An earlier RF model compilation targets `DPUCZDX8G_ISA1_B4096` and reports three DPU subgraphs and three CPU subgraphs (plus one USER input subgraph); CPU-assigned operations include two residual elementwise operations, a mean and a transpose. The compiled xmodel SHA-256 is `5449f8c2fef4671d58cb22b4e9b61b3519f7a9e36b32743b315a4612bd38b51b`; its MD5 agrees with the compiler log. This is a different compiled artifact from the newer two-DPU-subgraph B512 candidate reported above.

Separately, a DPUCZDX8G IP with B4096 configuration was synthesized out of context using Vivado 2024.2 on `xczu7ev-ffvc1156-2-e`: 52,343 LUT, 99,199 FF, 710 DSP48E2, 238 RAMB36E2 and 34 RAMB18E2 (255 block RAM tiles), with no black boxes listed in the utilization report. The synth_design log reports 166 s elapsed for that command; checkpoint export is separate. This IP-only estimate excludes CPU, memory system and integration, is not a routed timing or board result, and uses a different FPGA from the xc7z020 RF comparison. Although architecture names agree, the available evidence does not establish the complete hardware fingerprint, runtime compatibility or numerical correctness of this compiled xmodel on this IP; no end-to-end DPU inference or latency is claimed.

Recheck on the experiment PC: `rf/vitis_ai/compile.log`, `compiled/meta.json`, `partition_analysis.json`, `rf/dpu_synthesis/dpu_ooc.tcl`, `b4096_ooc/{dpu_conf.vh,console.log,utilization.rpt}`. SHA-256: configuration `8e040d0acc842260ffba02614d5c751d2f57f8a71b8333c4f052135acf0ad7d7`, utilization report `d96fff7d655fe4d7749b9bc52aac18374127b2ac9e8e06c894cddd5f7ce19469`, compiler log `3e2eea81db18a79b15586fc23c3ed584d3dcafd0f2c7d9a12d17f319e5c476c0`, partition analysis `bfcd0fa19c6ec584ec1b772e48f1be8bafadf5b4b39e54bcce52b696e095b154`.

### Prebuilt DPU reference platform inventory

The local Vitis AI 3.0 DPU reference design also contains `prj/Vivado/hw/pre-built/top_wrapper.xsa` (SHA-256 `4b1a389835bd5d73be189fba0993201d4e31f5e02cb99712f73b4d334098aa32`). Archive metadata describes a Vivado 2022.2 platform for `xczu9eg-ffvb1156-2-i` and includes a full bitstream. Its HWH identifies DPUCZDX8G 4.1 with three B4096 cores and PP/ICP/OCP 8/16/16; the reference documentation identifies ZCU102. This is a different device and system from both the xc7z020 RF board and the separate xczu7ev out-of-context synthesis above. The XSA's metadata reports hardware emulation unavailable, and the existence of its bitstream does not establish that the RF xmodel, driver and CPU partitions run on it or that a suitable board is available. [Reproducible metadata extraction and results](experiments/dpu-prebuilt-xsa-audit-20261214/). No FPGA runtime result or latency is claimed.

### FP32 RF resource synthesis retry: prior failure point passed

The corrected resource-strategy FP32 RF whole-model HLS synthesis previously failed with HLS 200-103 out of memory during RTL generation for `conv_2d_cl_float_float_config40_s` under a 20-GiB virtual-memory cap. A separate retry with a 32-GiB virtual-memory cap has now logged completion of RTL model creation for that same module and moved to the next add module. It reports 20.826 GB current allocated memory at that point, not a whole-run peak. The job is still running; this is a passed intermediate step, not a completed synthesis, resource result, RTL co-simulation, FPGA fit or accuracy result. Remote logs: `rf/hls4ml_squarepool_fp32_20261214/hls4ml_resource_rf_fix_synth/synth.log` and `hls4ml_resource_rf_fix_retry32g_20261214/{synth.log,status.txt}`. Memory limits and simultaneous host workload differ between attempts.

### 1,024-element serial ReLU unit: RTL retry passed

The standalone FP32 serial ReLU unit's XSim co-simulation passed three vectors / 3,072 values after increasing the open-file limit from 1,024 to 8,192. The RTL report measures 1,024 cycles latency and interval; retry wall time 1,994.36 s on the shared host includes testbench instrumentation and simulation. The original attempt failed in vector generation with EMFILE. This is a unit test, with fully partitioned arrays and no board interface; it is not whole-model RTL correctness, device fit, physical timing or FPGA inference. The prior HLS estimate was 1,026 cycles latency. [Source, reports and failure diagnosis](https://github.com/kimm240/hls4ml/blob/fix/vitis-resource-conv-large-reuse-20261214/benchmark-notes/vitis-resource-conv-large-reuse-20261214/serial-relu-1024-intermediate-20261214.md).

**Final retry outcome:** the above 32-GiB RF resource synthesis subsequently failed with HLS 200-103 out of memory while generating a later 1,024-element ReLU module; it then terminated with signal 11, exit 139, after 6,032.67 s wall time. The tool logged 30.540 GB allocated at command end. The caught unsupported array-partition option was still present; its intended limit was not applied. The separate serial-ReLU full-model candidate remains queued and its standalone unit passed co-simulation, which does not establish full-model success. [Failure evidence and limits](https://github.com/kimm240/hls4ml/blob/fix/vitis-resource-conv-large-reuse-20261214/benchmark-notes/vitis-resource-conv-large-reuse-20261214/rf-resource-retry32g-failure-20261214.md).

### Serial-ReLU FP32 RF: fresh full-model host C simulation

After removing a caught unsupported partition option from the queued serial-ReLU candidate's Tcl, an independent Vitis HLS C simulation used 220 RF inputs and 110 firmware files matching the queued project. Its 2,420 printed scores were within 1e-4 of the serial host reference (maximum 4.97e-5; printed-decimal precision limits this comparison), and all 220 top-1 results matched ONNX. Tool and separate score-check passed; wall time 13.63 s on the shared host. This is full-model host C simulation, not RTL or FPGA execution. The earlier empty test-input directory was populated with hash-checked fixtures before this run. The full-model synthesis and conditional 3-input RTL co-simulation remain queued. The FP32 graph and weights differ from the integer RF board model. [Fixture, scripts and results](https://github.com/kimm240/hls4ml/tree/fix/vitis-resource-conv-large-reuse-20261214/benchmark-notes/vitis-resource-conv-large-reuse-20261214/serial-rf-csim220-20261214).

### SmallCloudNet: corrected-Tcl whole-model host recheck

A separate HLS C simulation of the queued xc7z020 SmallCloudNet firmware, with the caught unsupported array-partition option removed without replacement, matched all 4,096 text-printed host reference scores for one exploratory image. The 215 firmware files matched the queued synthesis copy, and wall time was 320.42 s on the shared host. This confirms host behavior for that one input; it is not RTL, board inference or a new segmentation accuracy result. The prior eight-image analysis remains separate. [Evidence, source checks and conditional RTL queue](https://github.com/kimm240/hls4ml/blob/bench/smallcloud-memory-architecture/benchmark-notes/experiments/smallcloud-zynq25-retry-20261214.md).

### YOLO scalar testbench correction and host recheck

For the queued ZCU104 scalar-buffer YOLO project, the testbench's second and third expected-head diagnostic offsets were corrected; fixture dimensions are checked and missing files now cause failure instead of a default-zero run. The corrected testbench linked to the existing scalar host library was run on one real image. All 2,142,000 emitted head values and 2,142,000 expected diagnostic values matched saved host reference arrays within `atol=1e-5, rtol=1e-5`, with printed-decimal precision; host testbench wall time was 201.60 s. This checks the testbench against the same host model, not independent accuracy, fresh HLS C simulation, RTL or FPGA inference. The ZCU104 synthesis remains queued and is not the xc7z020 RF board. [Testbench, fixtures, check and scope](https://github.com/kimm240/hls4ml/blob/bench/yolo-zcu104-cap32-synth/benchmark-notes/experiments/yolov5n-cap64-zcu104-synth-retry-20261214.md).

### Allo-generated FP32 RF: 220-input whole-model RTL

An agent-adjusted Allo-generated full FP32 RF model, with five outer convolution pipeline directives changed to `off`, passed 220-input Verilog XSim co-simulation. All 2,420 scores were within 1e-4 of the hashed FP32 host reference (maximum error 7.62939453e-6); top-1 matched 220/220. Both reference and RTL top-1 matched 63/220 provided labels. The RTL report records 19,064-cycle latency and 19,065-cycle interval at a requested 40 ns; shared-host co-simulation wall time was 19,483.40 s. These are RTL simulation results, not physical board latency or timing closure. The model uses FP32 and differs from the integer RF board model; the original Allo schedule's synthesis is separate and still unfinished. [Report, scripts, hashes and caveats](https://github.com/kimm240/hls4ml/blob/bench/allo-rf-outer-pipeline-20261214/benchmark-notes/experiments/allo-original-scheduling-observation-20261214.md).

### ResNet-50 FINN stitched Verilator: build and runtime retry

A separate Verilator build finished after 22,137.26 s shared-host wall time but its first smoke could not load two floating-point-model dependencies. After selecting the matching Vitis libraries, the original driver failed on a missed timed event. An event-aware replacement passed 200 idle clock cycles with five scheduled events; a one-input full-model run has started after a 266-file memory-manifest check. This wrapper uses floating-point surrogates and the Xilinx C model; the idle smoke does not prove numerical or timing equivalence. No completed full-model inference, resource fit, FPGA timing or board result is established. [Failure details, fixes and running driver](experiments/resnet50-verilator-event-retry-20261214/).


### YOLOv5n scalar-buffer host evaluation, 2026-12-14

| Scope | FP32 ONNX CPU mAP50 / mAP50:95 | Scalar-buffer hls4ml host C++ mAP50 / mAP50:95 | Matched decoded output | Limit |
|---|---:|---:|---:|---|
| Same 96 COCO128 training-subset images | 0.558725 / 0.362032 | 0.558573 / 0.362324 | 205,632,000 / 205,632,000 values exact | Host execution and CPU decode/NMS; not held-out, RTL or FPGA validation. Fixed-point and FP32 differ. |

Evaluation wall 17,718.63 s under concurrent workloads is host evaluation time, not FPGA latency or build time. Details and hashes: [YOLO scalar-buffer experiment](https://github.com/kimm240/hls4ml/blob/bench/yolo-zcu104-cap32-synth/benchmark-notes/experiments/yolov5n-scalar-same96-completed-20261214.md).

### Integer RF hls4ml synthesis retry, 2026-12-14

The full matched model on xc7z020, 40 ns, failed during RTL generation after 10,984.53 s wall with an HLS out-of-memory exception under a 32 GiB process address-space cap. No complete synthesis resource or latency result is available. A separate same-source 44 GiB retry and a port-reshape candidate are queued; neither is a completed result. [Failure evidence and retry](experiments/rf-hls4ml-integer-32g-oom-20261214.md).


[December 15 remote continuation: synthesis failure and queued retries](remote-continuation-20261215.md).
