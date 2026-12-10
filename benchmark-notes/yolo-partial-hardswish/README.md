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
