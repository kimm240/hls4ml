# Vitis stream MaxPool with padding and overlap

The generated YOLOv5n HLS C simulation aborted in Vitis stream MaxPool: its 5×5 pooling uses stride 1 and padding 2, while the existing streaming implementation asserts zero padding and non-overlap.

This candidate adds a correctness-first full-image-buffered MaxPool path for padded or overlapping Vitis streams. Padding is excluded from the maximum rather than filled with zero, which matters for negative SiLU values. It supports one pixel per stream word and asserts that each output window has at least one valid input. Non-unit ONNX pool dilation is explicitly rejected. The existing fast path remains for unpadded non-overlapping pooling. Full-image buffering may have large BRAM, timing, and throughput costs; no synthesis or RTL result is claimed.

The focused host HLS C-simulation tests pass for 3×3 stride 1, 5×5 stride 1, 3×3 stride 2 with padding, and 2×2 stride 2 without padding. Each runs two frames including all-negative borders and compares with NumPy; a fifth test verifies dilation rejection. The first case failed on the original template with the same assertion seen in YOLO.

For the same YOLOv5n weights, a max fixed<32,16> graph with this candidate generated HLS source (9.386 s wall), compiled on the host (15.144 s), and completed one real-image full raw-head host C simulation (39.209 s command wall) under shared load. Outputs were finite but did not match FP32 ONNX Runtime within rtol=atol=1e-3: head maxima were 5.3844, 5.5053 and 8.5859, and mean absolute errors were 0.5374, 0.6098 and 0.9481. The source of the discrepancy is under investigation. These times are CPU execution/build times, not FPGA latency or agent development time. No detection accuracy, full RTL, synthesis, utilization or board execution is established.

Selected-layer tracing on the same image found mean absolute error 0.02345 at the first convolution, 0.08784 at convolution 10, 0.23435 at convolution 30 and 0.94807 at convolution 59. This localizes growing divergence but does not establish its cause. A wider fixed<24,10> default / max fixed<48,24> experiment is queued to test precision sensitivity.
