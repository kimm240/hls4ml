# Experimental ONNX InstanceNormalization extension

This out-of-tree experiment handles standard ONNX InstanceNormalization with
static batch-one channels-first tensors, constant scale and bias, and parallel
I/O on Vivado/Vitis. Accumulation and square root use floating-point operators;
input, output and weight quantization still follow hls4ml configuration.

It is not a production backend or a full-model correctness claim. The inputless precision-inference fix is included on this integration branch;
the regression tests do not monkeypatch Constant. Stream I/O, dynamic shapes
and dynamic scale/bias are explicitly rejected.
The existing generated-code RTL test passed on one 2x8 fixture; larger model
integration and accuracy/resource evaluation remain in progress.
