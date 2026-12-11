# Legacy DPU quantization and pooling investigations

All evaluations use the same RF weights, 220 calibration examples and 220 held-out examples as the baseline. The model and dataset are described in the adjacent README. All accuracy results are host quantizer simulation, not compiled DPU execution. FP32 accuracy was 63/220 (28.64%).

| Variant | Accuracy | FP32 class agreement | Observation |
|---|---:|---:|---|
| Default Conv2D quantizer | 45/220 (20.45%) | 119/220 (54.09%) | CPU pool and output fix |
| Average pool factored into 8 × 4 × 4 | 38/220 (17.27%) | 96/220 (43.64%) | First two pool ops CPU, last pool DPU; FP32 max difference 7.63e-6 |
| Equalization disabled | 41/220 (18.64%) | 97/220 (44.09%) | Host quantizer simulation |
| Bias correction disabled | 42/220 (19.09%) | 109/220 (49.55%) | Host quantizer simulation |
| Equalization and bias correction disabled | 45/220 (20.45%) | 115/220 (52.27%) | Host quantizer simulation |
| Final output fixed-point position manually changed from 6 to 2 | 44/220 (20.0%) | 122/220 (55.45%) | Compiled xmodel exists; host accuracy does not improve |

Default model output quantization is signed 8-bit with 6 fractional bits, range -2 to 1.984375. FP32 held-out outputs range -21.087 to 22.536; 25.87% of FP32 scores exceed 1.984 in absolute value, while 16.24% of quantized scores are exactly at one of the two limits. This is evidence of saturation, but changing only the final scale barely changes class agreement and does not restore accuracy; the full cause is unresolved. Intermediate quantization or other transforms may also contribute.

The pool factor experiment produced an xmodel but did not eliminate the CPU partition, and its accuracy fell. A fresh model instance for test quantization reproduced the baseline exactly. Three option configurations and the scale change each required approximately 1.9–2.0 seconds including Docker startup on the loaded host; pool-factor calibration plus held-out evaluation took 2.09 s and its compile 0.477 s. Times exclude development and image download. None constitutes an FPGA latency or resource measurement.
