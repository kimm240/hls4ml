# SmallCloudNet same-four-image segmentation comparison

Four exploratory 32x32 CloudSEN12+ test ROIs. hls4ml uses C simulation; Vitis AI uses CPU fake quantization with synthetic calibration. Different precisions and calibration apply.

| Path | FP32 pixel agreement | Label accuracy (valid pixels) | Mean IoU, classes with nonzero union |
|---|---:|---:|---:|
| fp32 | 1.0000 | 0.6606 | 0.3776 |
| vitis_ai_fakequant_syntheticcal | 0.8096 | 0.6880 | 0.3781 |
| hls_default | 0.8606 | 0.6194 | 0.3587 |
| hls_wide | 0.9985 | 0.6602 | 0.3760 |

Only four ROIs, approximate preprocessing and unknown original model training overlap; these numbers are descriptive, not representative accuracy. No RTL or FPGA latency is measured. See result.json for class IoU, confusion matrices and source hashes.
