# YOLOv5n FP32 baseline on the 96-image fake-quant split

The original YOLOv5n checkpoint was evaluated on the same ordered 96
COCO128 train2017 images used for the earlier raw-head fake-quant evaluation.
The image-name order and checkpoint SHA-256 were verified against the prior
result. Both runs used 640x640, batch 1, non-rectangular preprocessing,
confidence 0.001, NMS IoU 0.6 and maximum 300 detections.

| CPU execution | mAP50 | mAP50-95 |
|---|---:|---:|
| Original FP32 | 0.5587 | 0.3620 |
| Original raw-head fake quant + FP32 decode/NMS | 0.5127 | 0.3127 |
| Last 16 SiLUs approximated, raw-head fake quant | 0.5254 | 0.3187 |
| Last 32 SiLUs approximated, raw-head fake quant | 0.4305 | 0.2535 |
| All 57 SiLUs approximated, raw-head fake quant | 0.3839 | 0.2155 |

Approximated variants change the model function and use the original weights
without retraining. Fake quantization and FP32 decode/NMS run on CPU; these
are not DPU inference or latency results. The 96 images and calibration 32
are disjoint within COCO128, but all are from the COCO training subset.
The FP32 run used a separately provisioned host Python environment (PyTorch
2.14.1+cpu, torchvision 0.29.2+cpu, OpenCV 5.1.0, NumPy 2.2.6); the Vitis AI
fake-quant runs used a different environment, so library/version effects
remain a confounder.

FP32 evaluation wall time was 9.817 s, and the entire measured command was
13.455 s including setup; the host was shared. The evaluation reported mean
preprocess/inference/NMS times of 0.578/90.595/7.088 ms. These times describe
host CPU execution, not FPGA, and are not independent agent development time.
The [script](evaluate.py) needs the local YOLOv5 checkout, model and COCO128
data, as well as the local extra dependencies; they are not bundled here.
