# ResNet-50 matched-input numerical comparison

Snapshot from 2026-12-11. The script checks the evaluation input hashes, FP32 top-1 values, and the 32 calibration input hashes across Vitis AI and Brevitas. These paths use the same pretrained weights and calibration images, but different quantization methods.

| Path | CPU numerical validation | Top-1 equals FP32 |
| --- | --- | --- |
| Vitis AI host fake quant | 32 images | 28/32 |
| Brevitas host fake quant | 32 images | 25/32 |
| FINN rewritten QONNX | 32 images | 25/32 |
| hls4ml fixed32 C simulation | 1 completed image | 1/1 |

Vitis and FINN agree on 26/32. These COCO images have no ImageNet classification labels, so this is not an accuracy measurement. These are CPU computations, not DPU or FPGA executions. hls4ml changes 57 typedefs, and the Vitis and FINN quantizers differ. The hls4ml run was still executing when the snapshot was taken; regenerate the summary for later results. No latency, physical resources or development-time comparison follows from this table.

The result records SHA-256 hashes of the four source JSON files. The script depends on those files and the model and datasets in the experiment PC workspace; they are not all included in this branch, so this branch alone is not a fully reproducible experiment. The script's first run failed on a source field mismatch and a subsequent editing attempt produced a syntax error; the corrected script passed all assertions before this snapshot was recorded. No PR was submitted.
