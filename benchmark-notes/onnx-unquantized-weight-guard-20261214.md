# Experimental guard for missing unquantized weights

The ONNX-derived RF model reached `FuseBatchNormalization.match` with a directly constructed `WeightVariable` lacking `data_unquantized`; the optimizer raised `AttributeError` before HLS code generation. The candidate returns false for this optional fusion if any of its four original weight/scale/bias arrays are missing, rather than substituting potentially quantized data. Existing fusion behavior is unchanged when those arrays exist.

A focused pytest suite exercised each missing field and the existing-data path. Against branch `fix/onnx-initializer-wiring`, the four missing-field tests failed and the existing-data test passed; with this guard all five passed. The full RF graph subsequently generated HLS code, but host C++ compilation exposed a separate float average-pooling template issue, and full numerical correctness remains under investigation. Do not treat this as an upstream-ready fix or RTL validation.

This branch is based on the prior ONNX initializer-wiring branch. Experiment artifacts and conversion error traces are in remote `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/`. No PR has been opened.
