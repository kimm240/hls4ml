# Mixed precision activation sweep on matched CPU inputs

Same original ResNet-50 checkpoint, per-channel internal weights, first/final weights W8, same 32 calibration images and 32 disjoint unlabeled COCO evaluation images. Each entry is Brevitas CPU fake quantization, not FPGA inference:

| Internal weight / activation bits | FP32 top-1 agreement | Top-1 agreement with W6/A8 |
| --- | ---: | ---: |
| W6/A8 baseline | 25/32 | 32/32 |
| W6/A7 | 25/32 | 30/32 |
| W6/A6 | 22/32 | 29/32 |
| W4/A6 | 5/32 | 7/32 |

Although W6/A7 and W6/A8 each agree with FP32 25 times, only 24 of those matching cases are shared. These are direct-resize exploratory samples without ImageNet labels; top-1 agreement is not task accuracy. Each model's calibration, 32 CPU evaluations and QONNX export together took 30–34 seconds wall on a shared host. This excludes model development time and is not FPGA latency.

The automatic screening rule selected W6/A7 for FINN graph conversion and subsequent default-folding analytical estimate. Those results remain pending. No claim that A7 reduces actual BRAM use, preserves held-out accuracy, or fits a device is made yet. Source hashes, per-image predictions, selection and scripts are in `resnet50_comparison/finn/quant_mixed_activation_sweep_20261211/` and `quant_activation_best_finn_20261211/` on the benchmark PC. No PR.
