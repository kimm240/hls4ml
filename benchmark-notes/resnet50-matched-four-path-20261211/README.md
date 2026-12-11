# ResNet-50 matched-input numerical comparison

Snapshot from 2026-12-11. The script checks the evaluation input hashes, FP32 top-1 values, and the 32 calibration input hashes across Vitis AI and Brevitas. These paths use the same pretrained weights and calibration images, but different quantization methods.

| Path | CPU numerical validation | Top-1 equals FP32 |
| --- | --- | --- |
| Vitis AI host fake quant | 32 images | 28/32 |
| Brevitas host fake quant | 32 images | 25/32 |
| FINN rewritten QONNX | 32 images | 25/32 |
| hls4ml fixed32 C simulation | 4 completed images | 4/4 |

Vitis and FINN agree on 26/32. These COCO images have no ImageNet classification labels, so this is not an accuracy measurement. These are CPU computations, not DPU or FPGA executions. hls4ml changes 57 typedefs, and the Vitis and FINN quantizers differ. The four-image fixed32 hls4ml run has completed. No latency, physical resources or development-time comparison follows from this table.

The result records SHA-256 hashes of the four source JSON files. The script depends on those files and the model and datasets in the experiment PC workspace; they are not all included in this branch, so this branch alone is not a fully reproducible experiment. The script's first run failed on a source field mismatch and a subsequent editing attempt produced a syntax error; the corrected script passed all assertions before this snapshot was recorded. No PR was submitted.

## Timing snapshot

FP32 PyTorch CPU, batch 1 and one thread, on the same 32 inputs took a median 108.28 ms per forward plus output-to-NumPy conversion (minimum 102.28 ms, maximum 118.76 ms). This excludes preprocessing and postprocessing, ran on a shared host with no explicit warm-up, and is not a CPU–FPGA end-to-end comparison. Brevitas fake quant median was 312.05 ms; it is CPU emulation, not FPGA latency.

The Vitis AI experiment recorded 63.08 s for calibration, evaluation, export and compilation together; its xmodel compiler command alone took 6.71 s. FINN conversion after a saved checkpoint took 404.98 s. Separate codegen and serial IP synthesis used different calibration; no combined FINN total can be inferred. The first two hls4ml C simulations took 1537.18 and 1592.40 s on CPU and reused a prebuilt binary. Historical agent development start times were not captured. See timing_inventory.json for sample statistics, source hashes and limits.

The first two hls4ml outputs also match the FP32 top-five class ordering. Max absolute score errors are 0.0056494 and 0.00560034 respectively, evaluated from text files; see hls4ml_score_audit.json for hashes. Two unlabeled images are insufficient for an accuracy conclusion. The remaining cases are running.

The third completed hls4ml Csim image also matches FP32 top-5 order (883, 716, 94, 738, 708); maximum absolute score error 0.00609642. The prebuilt Csim took 1634.91 s on the shared CPU. Three unlabeled examples do not establish accuracy; the fourth image subsequently completed.

The fourth fixed32 Csim case completed in 1,706.74 s; its FP32 and Csim top-1 were both 340, and the top-5 ordering matched. Across all four cases, top-1 and top-5 order agree, with max absolute per-logit errors 0.00564940, 0.00560034, 0.00609642 and 0.00217551. These four unlabeled examples cannot establish accuracy. The separate fixed24 comparison for the remaining inputs is still in progress.
