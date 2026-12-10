# EuroSAT ResNet18 four-bit activation PTQ

Same pretrained weights and data partition as the 8-bit Brevitas experiment:
100 disjoint calibration examples and 200 class-balanced test examples.
Weights are per-output-channel 8-bit, input quantization 8-bit, and only ReLU
activation quantizers changed from 8 to 4 bits. No retraining or QAT was done.

| CPU fake-quant evaluation | Correct / 200 | Agreement with FP32 |
| --- | ---: | ---: |
| FP32 reference | 190 | 100% |
| 8-bit ReLU | 190 | 95.0% |
| 4-bit ReLU | 98 | 50.5% |

This particular post-training quantization configuration loses substantial
accuracy; it does not establish that 4-bit activations are impossible with
better calibration or quantization-aware training. The generated QONNX was
exported but not converted into a FINN hardware design. No FPGA resource or
latency result is implied. The NPZ contains per-sample fake-quant logits and
IDs. The model weights and dataset are not bundled; the scripts expect the
original remote workspace and pinned FINN/Brevitas environment.
