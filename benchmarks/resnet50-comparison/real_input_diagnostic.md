
## ResNet-50 exploratory real input: disagreement and follow-up

The ImageNet ResNet-50 input was a CloudSEN12+ sample resized from the
exploratory 32x32 RGB patch to 224x224 and normalized with ImageNet mean/std.
With the same input, CPU ONNX predicts class 293 and partial fixed<24,12>
HLS C simulation predicts class 80. Max/mean logit absolute errors are
2.08708/0.29269. This is one out-of-distribution input for ImageNet,
not a model accuracy evaluation, but it disproves general equivalence from
the earlier synthetic top-1 match. It is not an RTL or FPGA result.

To investigate fractional precision, a separate full-model C simulation is
running on the same input with 57 fixed<24,12> typedefs manually widened to
fixed<32,12>, leaving other intermediate types as generated. This tests an
intervention only; it cannot prove a cause or globally correct precision.
Artifacts and logs: resnet50_comparison/hls4ml_real_satellite_fixed24_20261210
and hls4ml_real_satellite_fixed32_diagnostic_20261210. First simulation wall
was 1768.85 s on a shared host and is not FPGA latency.
