# YOLOv5n hard-swish approximation: offload and output tradeoff

This is an experimental model change: 57 SiLU activations were replaced with `x * hardsigmoid(x)` using the same pretrained weights, without retraining. It is not numerically equivalent to the original model. Both versions used the same single all-zero smoke calibration and were compiled with Vitis AI 3.5 for ZCU104 DPUCZDX8G B4096. This calibration is insufficient to assess model accuracy.

| Compiler graph metric | Original SiLU | Approximate hard-swish |
|---|---:|---:|
| DPU partitions | 60 | 5 |
| CPU partitions | 64 | 7 |
| USER partitions | 1 | 1 |
| DPU hard-sigmoid ops | 0 | 57 |
| Graph upload ops | 87 | 13 |
| Graph download ops | 67 | 7 |

Counts describe compiler graph structure, not measured transfer volume, cycles or runtime. No DPU simulation or board inference was run.

On three FP32 CPU inputs (all zero, seeded random, and a simply resized bus image) the maximum absolute pre-NMS output differences were 300.30, 366.67 and 513.82 respectively; coordinates contribute to these absolute differences. On that one resized bus image, using confidence 0.25 and IoU 0.45, the original produced five detections (four class-0 person and one class-5 bus), while the approximation produced three class-0 person detections and no class-5 bus detection. This is a meaningful example of changed behavior, not a dataset mAP measurement or ground-truth assessment. The loss of a bus detection means the approximate graph cannot replace the original unconditionally; calibration, retraining or quantization-aware training and a representative validation set would be needed.

The 57 exact SiLU expansions to `x * sigmoid(x)` are a separate experiment: they preserve FP32 outputs closely but left 64 CPU partitions. Scripts require the remote `/work` workspace and licensed Vitis AI image; adapt paths before replay.
