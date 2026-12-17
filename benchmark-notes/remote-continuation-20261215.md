# Remote continuation, 2026-12-15

Workspace: `/home/user/ai-toolchain-benchmark-20261208` on the experiment PC. Local artifact paths below are relative to that workspace; they are not necessarily tracked in this repository.

| Model and flow | Observation | Scope and limits |
| --- | --- | --- |
| SmallCloudNet, hls4ml full model, xc7z020, 40 ns | `models/smallcloudnet_beavercube/hls4ml_serial_zynq25_reboot_20261215`: Vitis HLS 2024.2 exit 1, HLS 200-70 failed building synthesis data model. `csynth_design` elapsed 07:25:45; total elapsed 26,788.4 s; tool peak allocated memory 23.358 GB. | Synthesizability check had zero errors and one QoR warning, but synthesis did not complete. No valid FPGA resource or latency result. Launcher limited virtual address space to 24 GiB; observed VSZ reached 25,108,244 KiB just before termination. This suggests the limit but the error log does not explicitly identify allocation failure. Concatenation reported 32,768/65,536 load/store instructions. |
| SmallCloudNet retry | `models/smallcloudnet_beavercube/hls4ml_serial_zynq25_retry48g_20261215` prepared with 48 GiB virtual address-space limit. All 215 firmware files match the failed run by SHA-256. | Queued after existing jobs; waits for at least 55 GiB available memory and 50 GiB free disk. An independently queued conditional one-image RTL cosimulation compares 4,096 scores if synthesis succeeds. Neither queue transition nor result has been verified. |
| RF integer, hls4ml full model | Input reshape to 128 elements retries the full model, with a 4,096-bit port rather than the prior 8,192-bit port. Vitis HLS synthesis began 2026-12-15 around 22:38 KST in `rf/hls4ml_rf_input_reshape128_synth_reboot_20261215`. | Running at this snapshot; no full-model synthesis or RTL pass implied. Other synthesis and cosimulation attempts are serialized behind it. |
| EuroSAT ResNet18, hls4ml | 200 held-out images under CPU C simulation in `models/eurosat_resnet18/hls4ml_pool_compiler24/heldout200_precision32_reboot_20261215`. | Output log grew while child was active. It is buffered, so its line count does not reliably measure current progress. No final accuracy, RTL or board result yet. |
| ResNet50, FINN stitched Verilator | At 21 million simulated cycles, 13,530/150,528 input and 0/1,000 output handshakes in `resnet50_comparison/finn/realcal_verilator_full_inference5_reboot_20261215`. | Long external-interface stall observed, not proven internal deadlock. Simulation uses surrogate IP models; no full-model inference or equivalence established. Graph audit found all 261 inserted FIFOs at depth 2, a candidate to investigate, not a diagnosed cause. |

These are shared-host build/simulation observations, not FPGA board measurements. Agent development time is not reliably recorded for these attempts. Current status and command details are retained in `ACTIVE_GOAL_CHECKPOINT.md` on the experiment PC; queued runs and process IDs do not survive a reboot.


## 2026-12-16 reboot recovery

The experiment PC rebooted; the previously running RF synthesis, EuroSAT host simulation, FINN simulation and detached queues were interrupted. Their prior `running` status files are stale. The old FINN log reached 22 million cycles with input 13,530/150,528 and zero outputs; this is an observed external stall, not proof of internal deadlock.

At 09:39 KST a fresh RF reshape full-model synthesis began in `rf/hls4ml_rf_input_reshape128_synth_reboot_20261216`; a separate sequential queue runs the remaining RF and YOLO attempts, conditional cosimulations, and the 48 GiB SmallCloud retry. A fresh EuroSAT held-out-200 C simulation started in `models/eurosat_resnet18/hls4ml_pool_compiler24/heldout200_precision32_reboot_20261216` using the same recorded input, CPU-output and C-simulation-binary SHA-256 values as the interrupted attempt. Both restarts begin from the start; no uninterrupted combined build time, new accuracy, resource or RTL result is implied. Queue transitions remain untested and detached jobs do not survive reboot.

A new FINN simulation `resnet50_comparison/finn/realcal_verilator_full_fifo_sample_20261216` linked the existing model and began at 09:41 KST. Its driver samples ready/valid signals for 261 FIFO instances every million cycles; `fifo_index.json` maps each signal pair to a FIFO, and `summarize_snapshots.py` validates and summarizes samples. Synthetic two-snapshot and malformed-length checks passed. Samples are instantaneous and cannot prove absence of transitions, occupancy, deadlock, FPGA performance, or inference correctness. No sample was available at last check. Surrogate IP limits remain.

The [FIFO diagnostic sources](finn-fifo-diagnostic-20261216/) archive the driver, FIFO index, parser and launcher. The launcher contains experiment-PC absolute paths and depends on the generated Verilator model, input files and Xilinx libraries on that machine; the source archive alone is not a standalone reproduction environment.

The [reboot recovery scripts](reboot-queue-20261216/) archive the sequential queue, RF reshape synthesis and conditional cosimulation launchers, and EuroSAT evaluation script. They refer to experiment-PC paths and depend on source projects, fixtures, installed tools and other launchers; this is not a self-contained environment. The later queue stages were not exercised at the time of archiving.

At 1,000,000 simulated cycles the diagnostic accepted 3,270/150,528 input words, produced 0/1,000 output words and used 1,039.626 s shared-host wall time. Its [raw first sample](finn-fifo-diagnostic-20261216/infer_1000000.log) encodes ready/valid pairs for 261 FIFOs: six sampled `01` and 255 sampled `10`. This is an instantaneous partial-input observation before the earlier 13,530-word plateau. It does not establish FIFO occupancy, internal inactivity or deadlock and is not FPGA latency.

At 2,000,000 cycles input advanced to 4,578/150,528 words, output remained 0/1,000 and shared-host wall time was 2,224.743 s. The [two raw snapshots](finn-fifo-diagnostic-20261216/infer_2000000.log) contain 12 FIFOs sampled `01` and 249 sampled `10` at the second point. Six FIFO pairs changed from the first point: 8, 9, 11, 12, 15, 17. An earlier graph-only shortest-path audit includes 11, 12, 15 and 17 on one route between `DuplicateStreams_hls_0` and its nearest common descendant `ElementwiseAdd_hls_2`; the audit does not establish full path behavior or cause. Both samples precede the previous 13,530-input plateau. Periodic samples are not a continuous trace and cannot establish deadlock or model correctness.

At 3,000,000 cycles input advanced to 5,886/150,528 and output remained 0/1,000; shared-host wall time was 3,452.093 s. All 261 ready/valid pairs in the [third snapshot](finn-fifo-diagnostic-20261216/infer_3000000.log) matched the second, even though 1,308 input handshakes occurred between them. This directly illustrates why equal sampled snapshots do not establish absence of intervening activity or deadlock.

At 4,000,000 cycles, 7,194/150,528 input words were accepted and outputs remained 0/1,000; shared-host wall time was 4,680.164 s. The [fourth sample](finn-fifo-diagnostic-20261216/infer_4000000.log) matches the second and third sampled ready/valid pairs, despite 1,308 more input handshakes in each interval. These snapshots neither identify FIFO occupancy nor prove inactivity or deadlock, and the earlier input plateau has not yet been reached.

At 5,000,000 cycles, 8,508/150,528 input words had been accepted and outputs remained 0/1,000; shared-host wall time was 5,886.247 s. The [fifth sample](finn-fifo-diagnostic-20261216/infer_5000000.log) has the same 261 sampled ready/valid pairs as the second through fourth samples, although 1,314 input handshakes occurred since the fourth sample. These periodic samples cannot establish inactivity, occupancy or deadlock; the previous input plateau has not yet been reached.

At 11:31 KST on December 16, the running RF reshape synthesis log reported `HLS 214-414`: `ap_vld` could not be applied to the array input `rf_input` because the interface mode supports scalar types. The source requests cyclic reshape factor 128 and `ap_vld` for both input and output. HLS continued beyond the warning and extracted 18 dataflow processes. The actual generated interface, final synthesis result and any impact on the conditional cosimulation remain unverified; inspect the resulting report and RTL rather than assuming the requested input handshake was implemented.

At 6,000,000 cycles, 9,816/150,528 input words had been accepted and outputs remained 0/1,000; shared-host wall time was 6,984.521 s. The [sixth sample](finn-fifo-diagnostic-20261216/infer_6000000.log) has the same instantaneous ready/valid pairs as the fifth, despite 1,308 additional input handshakes. Periodic snapshots do not establish inactivity, occupancy or deadlock; this remains before the previous 13,530-input plateau.

At 7,000,000 cycles, 11,124/150,528 input words had been accepted and outputs remained 0/1,000; shared-host wall time was 8,081.487 s. The [seventh sample](finn-fifo-diagnostic-20261216/infer_7000000.log) has the same instantaneous ready/valid pairs as the sixth, despite 1,308 additional input handshakes. Periodic snapshots do not establish inactivity, occupancy or deadlock; this remains before the previous 13,530-input plateau.

At about 12:14 KST on December 16, the RF integer input-reshape-128 full-model synthesis failed with exit 1: `HLS 200-103` reported `Unexpected exception occurred: Out of Memory` during RTL generation. `csynth_design` elapsed 02:34:16 and reported allocated memory 42.916 GB at termination; the final tool summary reported peak allocated memory 39.745 GB, so these tool-reported values differ. `/usr/bin/time` reported 9,283.93 s elapsed, 9,226.08 s user and 52.92 s system. The launcher set a 44 GiB virtual address-space limit; this may have contributed, but the log does not explicitly attribute the exception to that limit. No complete synthesis resource or latency result is available. The sequential queue advanced to `rf/hls4ml_rf_static_integer_retry44g_reboot_20261215`, whose status was `synthesis_running` when checked. The failed attempt's logs remain on the experiment PC.

At 8,000,000 cycles, 12,438/150,528 input words had been accepted and outputs remained 0/1,000; shared-host wall time was 9,205.921 s. The [eighth sample](finn-fifo-diagnostic-20261216/infer_8000000.log) has the same instantaneous ready/valid pairs as the seventh, despite 1,314 additional input handshakes. Periodic snapshots do not establish inactivity, occupancy or deadlock; this remains before the previous 13,530-input plateau.

At 9,000,000 cycles, 13,530/150,528 input words had been accepted and outputs remained 0/1,000; shared-host wall time was 10,266.131 s. This equals the input plateau observed in the interrupted prior simulation, but a single new observation does not demonstrate a plateau in this run. In the [ninth sample](finn-fifo-diagnostic-20261216/infer_9000000.log), FIFO indices 6 and 7 changed from `10` to `01` relative to the eighth sample; other sampled pairs were unchanged. These are instantaneous ready/valid signals, not occupancy or proof of deadlock. Simulation continues.

A graph-only lookup in `realcal_full_stitch_attempt_20261212/stitched_model.onnx` places `StreamingFIFO_rtl_6` between `MVAU_hls_0` and `StreamingDataWidthConverter_rtl_2`, and `StreamingFIFO_rtl_7` between that width converter and `Pool_hls_0`. These correspond to indices 6 and 7 in the archived FIFO index; their 8M-to-9M sampled ready/valid change locates an observed interface state, not a root cause or continuous activity trace.

At 10,000,000 cycles, input remained 13,530/150,528 and output 0/1,000, unchanged from 9,000,000 cycles; shared-host wall time was 11,469.255 s. This reproduces an external handshake stall over one million sampled simulation cycles at the same input count as the interrupted earlier run. All 261 instantaneous ready/valid pairs in the [tenth snapshot](finn-fifo-diagnostic-20261216/infer_10000000.log) match the ninth. Equal periodic snapshots do not rule out intermediate transitions or prove internal deadlock; surrogate IP models also limit interpretation. Simulation continues.

A graph lookup of the 10M snapshot found `ready=0, valid=1` for FIFO IDs 0–9 and 11, 12, 15, 17. IDs 0–9 form a consecutive early-model chain from the external input through thresholding, padding, convolution input generation, MVAU and pooling toward the first duplicate-stream operator; IDs 11, 12, 15 and 17 lie on the previously identified graph route to `ElementwiseAdd_hls_2`. This describes instantaneous port conditions at one sampled cycle, not FIFO occupancy or a proven stall source. In particular, it does not distinguish downstream backpressure, insufficient FIFO depth, slow computation or surrogate-model behavior without continuous handshakes and further tests.

At 11,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 12,712.588 s. Thus the external handshake counters are unchanged over the 9M–11M sampling interval. All 261 instantaneous ready/valid pairs in the [eleventh snapshot](finn-fifo-diagnostic-20261216/infer_11000000.log) match the ninth and tenth snapshots. Sampling cannot exclude intermediate transitions or establish internal deadlock, and surrogate IP limits apply. Simulation continues.

At 12,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 13,962.823 s. External counters are unchanged over 9M–12M cycles. The [twelfth snapshot](finn-fifo-diagnostic-20261216/infer_12000000.log) matches the previous snapshot in all sampled pairs. This periodic signal sampling does not prove the absence of internal transitions or deadlock; the simulation uses surrogate IP and continues.

At 13,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 15,173.052 s. External counters are unchanged over the 9M–13M interval. The [thirteenth snapshot](finn-fifo-diagnostic-20261216/infer_13000000.log) matches the twelfth in all sampled pairs. These snapshots cannot exclude intervening transitions or prove internal deadlock; the simulation uses surrogate IP and continues.

At 14,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 16,286.525 s. External counters are unchanged over the 9M–14M interval. The [fourteenth snapshot](finn-fifo-diagnostic-20261216/infer_14000000.log) matches the thirteenth in all sampled pairs. This does not rule out intermediate transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

At 15,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 17,408.402 s. External counters are unchanged over the 9M–15M interval. The [fifteenth snapshot](finn-fifo-diagnostic-20261216/infer_15000000.log) matches the fourteenth in all sampled pairs. This cannot rule out intermediate transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

At 16,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 18,532.055 s. External counters are unchanged over the 9M–16M interval. The [sixteenth snapshot](finn-fifo-diagnostic-20261216/infer_16000000.log) matches the fifteenth in all sampled pairs. Periodic snapshots cannot rule out intermediate transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

RF full integer hls4ml original-input retry (`hls4ml_rf_static_integer_retry44g_reboot_20261215`) ended `synthesis_failed` on 2026-12-16: [log tail](reboot-queue-20261216/rf-integer44g-failure-tail.log). Vitis HLS reported `HLS 200-103` out of memory while generating RTL for `multithreshold_ap_fixed_33_33_5_3_0_ap_int_32_config31_s`; csynth elapsed 02:35:47, tool-reported allocated memory at failure 42.909 GB and summary peak 39.737 GB. External `time -p` was real 9,372.17 s, user 9,310.54 s, system 53.31 s. This run had a 44 GiB virtual-memory limit, which may have contributed; the log does not establish whether removing it would suffice. No completed synthesis/resource or RTL cosimulation result exists for this attempt. The queue skipped its conditional cosimulation and advanced to the RF FP32 serial synthesis.

At 17,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 19,530.108 s. External counters are unchanged over 9M–17M cycles. The [seventeenth snapshot](finn-fifo-diagnostic-20261216/infer_17000000.log) matches the preceding snapshot in all sampled pairs. Periodic snapshots do not exclude intervening transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

At 18,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 20,496.244 s. External counters are unchanged over 9M–18M cycles. The [eighteenth snapshot](finn-fifo-diagnostic-20261216/infer_18000000.log) matches the preceding snapshot in all sampled pairs. Periodic snapshots do not exclude intervening transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

At 19,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 21,582.772 s. External counters are unchanged over 9M–19M cycles. The [nineteenth snapshot](finn-fifo-diagnostic-20261216/infer_19000000.log) matches the preceding snapshot in all sampled pairs. Periodic snapshots do not exclude intervening transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

At 20,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 22,812.638 s. External counters are unchanged over 9M–20M cycles. The [twentieth snapshot](finn-fifo-diagnostic-20261216/infer_20000000.log) matches the preceding snapshot in all sampled pairs. Periodic snapshots do not exclude intervening transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

At 21,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 24,037.854 s. External counters are unchanged over 9M–21M cycles. The [twenty-first snapshot](finn-fifo-diagnostic-20261216/infer_21000000.log) matches the preceding snapshot in all sampled pairs. Periodic snapshots do not exclude intervening transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

At 22,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 25,173.803 s. External counters are unchanged over 9M–22M cycles. The [twenty-second snapshot](finn-fifo-diagnostic-20261216/infer_22000000.log) matches the preceding snapshot in all sampled pairs. Periodic snapshots do not exclude intervening transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

RF FP32 serial hls4ml synthesis (`hls4ml_resource_rf_serial_relu_reboot_20261215`) ended `synthesis_failed` on 2026-12-16: [log tail](reboot-queue-20261216/rf-fp32-serial-failure-tail.log). HLS reported `HLS 200-103` out of memory while generating RTL for `add_float_float_float_config21_s`; csynth elapsed 02:04:11, allocated memory at failure 22.930 GB, summary peak 21.415 GB. External `time -p`: real 7,467.51 s, user 7,434.19 s, system 30.95 s. The launcher set a 24 GiB virtual-memory limit; it may have contributed, but a higher-limit retry is not established to succeed. No complete synthesis/resource or RTL cosimulation result was produced by this attempt. The queue advanced to YOLO synthesis; RF serial cosimulation remains conditional on successful synthesis.

A 48 GiB virtual-memory retry of the same RF FP32 serial synthesis was prepared at `rf/hls4ml_squarepool_fp32_20261214/hls4ml_resource_rf_serial_relu_retry48g_20261216`. Its [watcher](reboot-queue-20261216/rf-fp32-retry48g-wait_and_run.sh) waits for the existing queue to reach `attempts_terminal`, checks hashes of firmware, test data, testbench, build configuration and fixture identity against the failed run, then invokes the [launcher](reboot-queue-20261216/rf-fp32-retry48g-run_synth.sh). The launcher requires at least 55 GiB available memory and 50 GiB free disk before starting; the retry changes the virtual-memory cap from 24 to 48 GiB. This is a queued attempt, not a result; both queue and watcher are lost on reboot and must be inspected before restarting. No cosimulation is implied by synthesis success.

At 23,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 26,253.773 s. External counters are unchanged over 9M–23M cycles. The [twenty-third snapshot](finn-fifo-diagnostic-20261216/infer_23000000.log) matches the preceding snapshot in all sampled pairs. Periodic snapshots do not exclude intervening transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.

At 24,000,000 cycles, input remained 13,530/150,528 and output 0/1,000; shared-host wall time was 27,813.856 s. External counters are unchanged over 9M–24M cycles. The [24M and preceding snapshots](finn-fifo-diagnostic-20261216/infer_24000000_tail.log) match in all sampled pairs. Periodic snapshots do not exclude intervening transitions or prove internal deadlock; surrogate IP limits apply. Simulation continues.


### FINN surrogate-IP FIFO diagnostic: 25 million cycles (2026-12-16)

At 25,000,000 cycles the live Verilator diagnostic reported input 13,530/150,528 and output 0/1,000; shared-host wall time was 30,125.932 s. The 522 sampled ready/valid bits (261 pairs) match the 24M snapshot. The raw observations are archived in [infer_25000000_tail.log](finn-fifo-diagnostic-20261216/infer_25000000_tail.log); `fifo_index.json` maps the pairs. These sparse instantaneous samples do not establish continuous inactivity or a deadlock, and the surrogate-IP stitched simulation is not proof of actual IP behavior. The diagnostic was still running at observation time; no inference accuracy or FPGA latency is inferred.


### EuroSAT ResNet18 held-out C simulation: partial prefix (2026-12-16)

The still-running 200-image x86 hls4ml C simulation had flushed 44 complete output rows. For this ordered prefix only, hls4ml and CPU each classified 42/44 correctly and agreed on top-1 for 44/44; maximum absolute logit difference was 0.029571716. [Partial raw logits, labels, row IDs, CPU logits, and run hashes](eurosat-heldout200-partial-20261216.json) are preserved. This prefix is not the final 200-image accuracy, and buffering may mean additional samples have been processed but not flushed. These are host C-simulation observations, not RTL or FPGA measurements.


### EuroSAT parallel continuation (2026-12-16)

To reduce the 200-sample wall time while preserving the original run, launched two additional host C-simulation processes for zero-based input ranges [96,148) and [148,200); the original continues from the start and will cover [0,96). Each uses the identical executable and weight path. Both slices of input and reference prediction files were checked byte-for-byte against the original; [manifests, hashes, and launchers](eurosat-heldout200-shards-20261216.json) record provenance. Each separate process reports its own exit status, elapsed wall time and output row count. The original continues past 96, so overlapping results should be compared when available; a combined 200-row result requires exactly ordered coverage, successful shard exit and identity verification. At launch neither shard had completed. Parallel shared-host wall time is not FPGA latency; retain individual run timing and distinguish this from the original serial run.


A third identical-executable shard for [44,96) was subsequently launched after checking its input slices against the original. The planned combined result now uses the archived [0,44) prefix and shards [44,96), [96,148), and [148,200); the original serial run remains active and provides overlap checks. The [merge script](eurosat-heldout200-merge-20261216.py) checks dataset and binary hashes, shard success and input hashes, row alignment, finite 200×10 outputs, and any available original-run overlap before computing metrics. Its initial test correctly rejected the still-running shard. It must be rerun once all shards complete; no combined accuracy is claimed yet.


A detached [merge watcher](eurosat-heldout200-wait-merge-20261216.sh) now waits for all three shard launchers to report completion and invokes the guarded merger. On a failed or missing launcher it stops without creating a final result; a timing race at process exit can also conservatively stop it, requiring inspection and a manual rerun of `merge.py`. The watcher was observed running with status `waiting`. It does not survive a remote reboot and does not upload results automatically.


The [merger fixture test](eurosat-heldout200-merge-test-20261216.py), run from the remote benchmark root with `./hls4ml-isolated-py312/bin/python`, passed: synthetic ordered 200-row outputs merged with the expected accuracy and six overlapping rows, and a deliberately corrupted overlap was rejected without a combined result. This exercises merge logic only; it is not a model inference result.


Each of the three parallel EuroSAT C-simulation shards has emitted its first prediction. For zero-based rows 44, 96 and 148, both CPU and hls4ml predictions matched their labels (classes 1, 8, 1 respectively). [Raw logs, logits, row IDs, and manifests](eurosat-shard-first-outputs-20261216.json) are preserved. These three selected rows are a partial observation, not the final 200-image accuracy; all shards were still running when observed.


### FINN surrogate-IP diagnostic: 26 million cycles (2026-12-16)

At 26,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 32,428.741 s. All 522 sampled ready/valid bits matched the 25M snapshot. [Raw 25M and 26M snapshots](finn-fifo-diagnostic-20261216/infer_26000000_tail.log) are archived; `fifo_index.json` maps the 261 pairs. These instantaneous sparse samples do not prove continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. No accuracy or hardware latency has been measured.


### Conditional YOLOv5n raw-head RTL co-simulation (2026-12-16)

The [watcher/launcher](yolo-cosim1-wait-and-run-20261216.sh) was syntax-checked and observed waiting for the ongoing ZCU104 synthesis. Only if synthesis completes with its report does it wait for the existing queue and RF retry, check available RAM/disk, verify the existing one-real-image input and host-reference hashes, copy the synthesized project in isolation, and attempt Vitis HLS RTL co-simulation with all three full raw heads. It uses a 32 GiB virtual-memory limit. Failure, a missing process, or a missing report is recorded rather than counted as a pass. Even an eventual tool-level pass is marked `output_comparison_pending`: the guarded testbench checks fixture shape but does not numerically compare its outputs, so the RTL scores must still be compared against host results before claiming functional equivalence. Decode and NMS are outside this raw-head test. The long-running job and watcher do not survive reboot; no RTL result exists yet.


A [raw-head comparison script](yolo-compare-raw-heads-20261216.py) is prepared for a future RTL dump: it verifies the host-reference hash, requires all 2,142,000 finite scores, and reports per-head max/mean absolute error and RMSE. A synthetic full-size test placed an error at the second-head boundary and confirmed its detection; a truncated dump was rejected. No tolerance or numerical equivalence is claimed, and text formatting limits precision. Run the comparator only after obtaining and identifying the actual RTL dump; no RTL result exists at preparation time.


### FINN surrogate-IP diagnostic: 27 million cycles (2026-12-16)

At 27,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 33,991.814 s. All 522 sampled ready/valid bits matched the 26M snapshot. [Raw 26M and 27M snapshots](finn-fifo-diagnostic-20261216/infer_27000000_tail.log) are archived; `fifo_index.json` maps the 261 pairs. These sparse instantaneous samples do not prove continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. No inference accuracy or hardware latency is inferred.


### FINN surrogate-IP diagnostic: 28 million cycles (2026-12-16)

At 28,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 35,254.668 s. All 522 sampled ready/valid bits matched the 27M snapshot. [Raw 27M and 28M snapshots](finn-fifo-diagnostic-20261216/infer_28000000_tail.log) are archived; `fifo_index.json` maps the 261 pairs. Sparse instantaneous samples do not prove continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. No inference accuracy or hardware latency is inferred.


### FINN surrogate-IP diagnostic: 29 million cycles (2026-12-16)

At 29,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 36,525.972 s. All 522 sampled ready/valid bits matched the 28M snapshot. [Raw 28M and 29M snapshots](finn-fifo-diagnostic-20261216/infer_29000000_tail.log) are archived; `fifo_index.json` maps the 261 pairs. Sparse instantaneous samples do not prove continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. No inference accuracy or hardware latency is inferred.


### FINN surrogate-IP diagnostic: 30 million cycles (2026-12-16)

At 30,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 37,789.889 s. All 522 sampled ready/valid bits matched the 29M snapshot. [Raw 29M and 30M snapshots](finn-fifo-diagnostic-20261216/infer_30000000_tail.log) are archived; `fifo_index.json` maps the 261 pairs. Sparse instantaneous samples do not prove continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. No inference accuracy or hardware latency is inferred.


### FINN per-cycle FIFO transition diagnostic (2026-12-16)

A separate simulation has been compiled and started while the original 30M+ run continues. It reuses the same surrogate-IP Verilator build and input; the pre-run memory check reported 266 files and zero mismatches. For each of 261 ready/valid pairs, the modified driver samples once immediately before each rising edge for zero-based cycles [10,000,000, 11,000,000), counts changes between successive sampled pair states (999,999 comparisons), prints the count vector and exits as a diagnostic, without claiming full inference. This is stronger than million-cycle snapshots for those sampled edges, but it does not observe every intra-cycle transition or prove behavior of actual IP. [Driver (gzip/base64)](finn-fifo-diagnostic-20261216/cycle_transition_driver.cpp.gz.b64) and [launcher](finn-fifo-diagnostic-20261216/cycle_transition_launch.sh) are preserved; decode the driver with `base64 -d ... | gzip -d > driver.cpp`. Pair indices use the existing `fifo_index.json`. The separate simulator was observed running; no transition counts are available yet, and wall time is shared-host time, not FPGA latency.


### FINN surrogate-IP diagnostic: 31 million cycles (2026-12-16)

At 31,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 39,692.248 s. All 522 sampled ready/valid bits matched the 30M snapshot. [Raw 30M and 31M snapshots](finn-fifo-diagnostic-20261216/infer_31000000_tail.log) are archived; `fifo_index.json` maps the 261 pairs. Sparse instantaneous samples do not prove continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. The separately running per-cycle transition diagnostic may strengthen evidence for its selected window; no inference accuracy or hardware latency is inferred.


### FINN surrogate-IP diagnostic: 32 million cycles (2026-12-16)

At 32,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 41,666.868 s. All 522 sampled ready/valid bits matched the 31M snapshot. The [raw 32M snapshot](finn-fifo-diagnostic-20261216/infer_32000000_tail.log) is archived; `fifo_index.json` maps the 261 pairs. Sparse instantaneous samples do not establish continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. The separate per-cycle transition diagnostic remains running; no inference accuracy or hardware latency is inferred.


### FINN surrogate-IP diagnostic: 33 million cycles (2026-12-16)

At 33,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 43,653.530 s. All 522 sampled ready/valid bits matched the 32M snapshot. The [raw 33M snapshot](finn-fifo-diagnostic-20261216/infer_33000000_tail.log) is archived; `fifo_index.json` maps the 261 pairs. Sparse instantaneous samples do not establish continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. The separate per-cycle transition diagnostic remains running; no inference accuracy or hardware latency is inferred.


At 3M cycles the separate per-cycle diagnostic had accepted 5,886/150,528 inputs and produced 0/1,000 outputs. Its progress counts and all 522 sampled ready/valid bits matched the original simulation at the same cycle; shared-host wall times were 5,934.306 s and 3,452.093 s respectively. The [checkpoint comparison](finn-fifo-diagnostic-20261216/cycle-transition-3000000-comparison.json) preserves both snapshots. This checkpoint does not establish matching behavior at every cycle; the planned transition-count window is [10M, 11M), and no transition results are available yet.


### FINN surrogate-IP diagnostic: 34 million cycles (2026-12-16)

At 34,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 45,647.159 s. All 522 sampled ready/valid bits matched the 33M snapshot. The [raw 34M snapshot](finn-fifo-diagnostic-20261216/infer_34000000_tail.log) is archived; `fifo_index.json` maps the 261 pairs. Sparse instantaneous samples do not establish continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. The separate per-cycle transition diagnostic remains running; no inference accuracy or hardware latency is inferred.


At 4M cycles the separate per-cycle diagnostic had accepted 7,194/150,528 inputs and produced 0/1,000 outputs. Its progress counts and all 522 sampled ready/valid bits matched the original simulation at the same cycle; shared-host wall times were 7,928.404 s and 4,680.164 s respectively. The [checkpoint comparison](finn-fifo-diagnostic-20261216/cycle-transition-4000000-comparison.json) preserves both snapshots. This checkpoint does not establish matching behavior at every cycle; the planned transition-count window is [10M, 11M), and no transition results are available yet.


### FINN surrogate-IP diagnostic: 35 million cycles (2026-12-16)

At 35,000,000 cycles the live diagnostic reported input 13,530/150,528, output 0/1,000, and shared-host wall time 47,644.931 s. All 522 sampled ready/valid bits matched the 34M snapshot. The [raw 35M snapshot](finn-fifo-diagnostic-20261216/infer_35000000_tail.log) is archived; `fifo_index.json` maps the 261 pairs. Sparse instantaneous samples do not establish continuous inactivity or deadlock, and surrogate-IP simulation does not establish actual IP behavior. The separate per-cycle transition diagnostic remains running; no inference accuracy or hardware latency is inferred.


At 5M and 6M cycles, the separate per-cycle diagnostic matched the original execution's input/output counts and all 522 sampled ready/valid bits at each checkpoint. Input counts were 8,508 and 9,816 of 150,528, respectively; output remained 0/1,000. Shared-host diagnostic wall times were 9,926.623 s and 11,925.783 s; original wall times were 5,886.247 s and 6,984.521 s. Both snapshots are preserved in the [5M](finn-fifo-diagnostic-20261216/cycle-transition-5000000-comparison.json) and [6M](finn-fifo-diagnostic-20261216/cycle-transition-6000000-comparison.json) comparisons. These sparse checkpoints do not establish matching behavior at every cycle; the planned transition-count window remains [10M, 11M), with no transition results yet.


### Remote reboot and restart (2026-12-17 KST)

The remote host was reachable again after a reboot; the earlier process IDs were absent. The previous EuroSAT original output contained 69 complete lines, and each of the three interrupted shard files contained 24 lines. Their prior logs and output files were preserved. Three 52-row shards were restarted under `models/eurosat_resnet18/hls4ml_pool_compiler24/heldout200_shards_restart_20261217` with the same binary, input files and manifest. An initial launch failed immediately because the copied directories lacked the weights symlink; its error logs were saved as `first_attempt_missing_weights.log`, the links were restored from the originals, and all three simulation processes were observed running. A watcher runs the existing hash, overlap and row-coverage checks before merging; the resulting accuracy is pending.

The interrupted YOLOv5n ZCU104 synthesis was restarted from source in `yolo/yolov5n_raw_heads_hls4ml_20261211/cap64_scalar_zcu104_restart_20261217`; a Vitis HLS process was observed in synthesis. The FINN per-cycle surrogate-IP diagnostic was restarted in `resnet50_comparison/finn/realcal_verilator_cycle_transitions_20261217_restart` and observed running after its memory verification. These are fresh runs, not resumed internal computation; elapsed times from interrupted runs must not be presented as completion times. The old sequential RF and YOLO co-simulation watchers did not survive reboot and have not yet been re-established for this new synthesis directory. No new accuracy, RTL equivalence, or hardware latency result is claimed.


The earlier note that the post-synthesis watchers had not been re-established is superseded: [restart queue](restart-20261217-queue.sh) was syntax-checked and observed waiting for the specific restarted YOLO launcher. Once its terminal status is verified, the queue attempts the previously prepared RF stream 220-sample co-simulation; only after that ends, and only if YOLO synthesis succeeded, it attempts the [one-image YOLO raw-head co-simulation](restart-20261217-yolo-cosim.sh). Resource, source-report and fixture hash guards remain in place. The YOLO testbench still requires numerical output comparison before equivalence can be claimed. The [EuroSAT merge watcher](restart-20261217-eurosat-merge-watcher.sh) waits for all three restarted shards and applies the existing identity, shape and overlap checks. All queues require the machine to remain on; no new co-simulation result is available yet.


A second [restart queue](restart-20261217-retry48g-queue.sh) was syntax-checked and observed waiting for the preceding queue process. After that queue reaches its recorded terminal status, it checks SHA-256 identity of the copied firmware, fixtures and build configuration before attempting the RF serial FP32 48 GiB synthesis retry and then the SmallCloudNet 48 GiB synthesis retry. The source-versus-copy precheck matched 117 RF files and 221 SmallCloudNet files. Each synthesis is guarded by available memory and disk; the SmallCloudNet [one-image co-simulation](restart-20261217-smallcloud-cosim.sh) is conditional on a synthesis report. Nothing has yet passed or failed in these future attempts; the queue is reboot-volatile.
