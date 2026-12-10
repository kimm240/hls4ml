# EuroSAT weight capacity sanity check

The original ONNX has 11,172,032 Conv/Gemm weight elements. If each element
is stored as an uncompressed 8-bit integer, these weights alone occupy
11,172,032 bytes (11.17 MB). The ZCU104 part has 624 BRAM18 and 96 URAM,
whose combined nominal bit capacity is 4,976,640 bytes (4.98 MB); usable
capacity depends on memory aspect ratios, packing and other logic.

This is a model-size calculation, not an implementation utilization or
proof that the model cannot be implemented. Biases, activations, thresholds,
and control add storage demands, while distributed RAM, external DDR, model
partitioning/time-multiplexing, lower precision and compression offer different
tradeoffs. This calculation does not assume all storage must be BRAM/URAM.
It helps interpret why the current fully streamed FINN architecture's
analytical BRAM estimate greatly exceeds the device. The script requires the
original model.onnx and ONNX Python package; weights are not bundled.
