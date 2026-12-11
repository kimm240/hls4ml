# YOLOv5n FP32 activation approximations on the same 96 images

Original and three selectively modified models used the same original
checkpoint, ordered 96 COCO128 training-subset images, validation settings
and host Python environment. A SiLU was replaced by x*hardsigmoid(x);
weights were not retrained.

| FP32 CPU model | Replaced SiLUs | mAP50 | mAP50-95 | Evaluation wall |
|---|---:|---:|---:|---:|
| Original | 0 | 0.5587 | 0.3620 | 9.82 s |
| Last 16 | 16 | 0.5586 | 0.3524 | 10.57 s |
| Last 32 | 32 | 0.4678 | 0.2817 | 10.17 s |
| All | 57 | 0.4007 | 0.2336 | 10.38 s |

The three-variant command wall time was 34.70 s, including setup. These
numbers measure CPU evaluation, not FPGA latency or agent development time.
The selected variants change model behavior. This small set is drawn from
training data and is not an independent accuracy benchmark. The earlier
fake-quant runs used a different software environment, so differences
between those runs and these FP32 runs also include possible library effects.

[evaluate-approximations.py](evaluate-approximations.py) uses the same
ordered-image and weight-hash checks as the baseline script. The local model,
dataset, YOLOv5 source and Python dependencies are required.
