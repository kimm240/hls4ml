# Selective YOLOv5n hard-swish experiments

These variants change the original model's activation function without retraining and retain the same pretrained weights. SiLU modules were numbered in recursive PyTorch module traversal order, not by a standardized ONNX layer numbering. The first 57 entries and their exact module names are recorded in the sweep output in the remote workspace. Selection used only the first simply resized bus image; results for the second image were examined afterward. Both remain exploratory inputs, and no claims of dataset mAP, quantized detection quality or board performance follow.

FP32 CPU NMS uses confidence 0.25, NMS IoU 0.45. Matches below require the same class and greedy one-to-one IoU >= 0.5 against original detections; this compares with the model, not ground truth.

| Variant | SiLU modules replaced | First image matched / baseline detections | Second image matched / baseline detections | DPU / CPU partitions |
|---|---:|---:|---:|---:|
| Original | 0 | 5/5 | 2/2 | 60 / 64 |
| Last 16 | 16 | 5/5 | 2/2 | 45 / 48 |
| Last 32 | 32 | 5/5 | 0/2 | 30 / 32 |
| All | 57 | 3/5 | 2/2 | 5 / 7 |

The last-32 candidate was selected after observing the first image and then failed both class/IoU matches on the second: three candidate detections were produced but none met the matching threshold against the two original detections. The last-16 pattern matches these two examples, but its selection was informed by both and is not a validated accuracy result. Other matching counts and variants are in `two-image-summary.json`.

Partition counts come from Vitis AI 3.5 ZCU104 DPUCZDX8G B4096 compilation with a single all-zero smoke calibration input for all variants. They are not latency or actual transfer measurements; the test did not execute the quantized graph or DPU. A representative labeled dataset, representative calibration, and possibly fine tuning are required to assess deployment viability. The native FP32 measurements exclude the effects of quantization.

## COCO128 labeled FP32 evaluation

All 128 images and labels were evaluated using the same YOLOv5 validation pipeline, 640 input, batch 1, rectangular letterbox, confidence 0.001, NMS IoU 0.6, and the same checkpoint. COCO128 is a subset of COCO train2017 and is not an independent held-out benchmark; the original model may have trained on these images. The layer patterns were selected using other sample images, but the table is still exploratory and has not validated the quantized graphs.

| Variant | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| Original | 0.6101 | 0.4965 | 0.5528 | 0.3513 |
| Last 16 approximated | 0.6516 | 0.4750 | 0.5420 | 0.3377 |
| Last 32 approximated | 0.5852 | 0.4065 | 0.4584 | 0.2690 |
| All 57 approximated | 0.4990 | 0.3499 | 0.3856 | 0.2212 |

These are FP32 CPU metrics with no retraining, not DPU results. They cannot be directly combined with the single-zero-input quantized compilation's partition counts to assert a deployed accuracy/performance outcome. The full precision metrics, archive hash, weight hash and settings are in `coco128-summary.json`; dataset images and labels are not committed. `coco128_approx_eval.py` records the reproducible evaluation procedure.

## 32-image calibration and 96-image evaluation

For a separate square-input setup, 32 images were used for calibration and 96 disjoint images for evaluation, all from COCO128 train2017. FP32 CPU mAP50–95 on the 96 was 0.3620, 0.3524, 0.2817 and 0.2336 for original, last16, last32 and all57 respectively. All four fake-quantized decoded-output models scored 0.0 mAP50–95; they must not be considered deployable as-is. The four graphs compiled for the same DPU target using their 32-image calibration and retained DPU/CPU partition counts 60/64, 45/48, 30/32 and 5/7 respectively. Compiler results do not prove functional DPU execution.

A separate original-model raw-head plus CPU-decode experiment restored CPU fake-quant mAP50–95 to 0.3127 on exactly the same 96 filenames. It is documented on `bench/yolo-raw-head-cpu-decode`; that recovery should not be assumed for the approximations until their own raw-head evaluations finish. `coco128-fakequant-summary.json` and `coco128-calibrated-partitions.json` contain the paired metrics and compiled partition details. The split is disjoint between calibration and evaluation but remains part of the pretrained model's training domain, not independent held-out validation.
