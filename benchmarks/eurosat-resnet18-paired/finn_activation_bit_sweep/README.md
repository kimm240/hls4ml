# EuroSAT activation precision sweep

Same pretrained weights, per-channel 8-bit weights, 8-bit model input, 100
disjoint calibration samples, and 200 class-balanced evaluation samples.
Only ReLU bit width changes. All runs are CPU Brevitas fake quantization with
post-training calibration; no retraining or quantization-aware training.

| ReLU bits | Correct / 200 | Agreement with FP32 |
| ---: | ---: | ---: |
| 4 | 98 | 50.5% |
| 5 | 143 | 73.5% |
| 6 | 179 | 91.0% |
| 7 | 187 | 93.5% |
| 8 | 190 | 95.0% |
| FP32 | 190 | 100% |

The collector checks that row IDs and labels agree across the five runs.
This is only one 200-image subset, one calibration procedure and one
checkpoint. Differences are not FPGA measurements or statistically conclusive
accuracy comparisons; QONNX exports have not been validated as FINN hardware.
Per-sample logits for 5--7 bits are included. The 4-bit data is in the
adjacent finn_activation4_ptq directory; the 8-bit baseline is in the
benchmark workspace. The scripts require the original model and data.
