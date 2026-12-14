# ONNX initializer shape lookup experiment

A standard PyTorch-exported FP32 RF ONNX model places weights and bias in `graph.initializer` without duplicating them in `graph.input` or `value_info`. The baseline hls4ml `get_input_shape` searched only graph values, outputs and inputs, then failed on `head.weight`. The candidate also reads shape dimensions directly from the initializer TensorProto while preserving the existing behavior for scalar shapes and missing names.

Three focused tests cover tensor initializers, a scalar initializer, and a genuinely missing input. The baseline had two failures and one pass; the candidate passed all three. The actual RF ONNX moved past the missing-weight-shape error with this change and next reached the independent channels-last conversion requirement. That is not an end-to-end conversion or FPGA validation.

This branch is based on `fix/onnx-initializer-wiring`, not upstream main. Local experiment: `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/`. Broader operator, symbolic dimension, sparse initializer, and downstream model coverage remains to be assessed. No PR has been opened.
