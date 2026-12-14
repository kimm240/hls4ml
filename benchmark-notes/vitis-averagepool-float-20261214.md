# Experimental Vitis float average-pooling template fix

A same-weight FP32 RF model reached generated C++ compilation but failed in `pad_val<float, Average>`: the generic switch instantiates the max-padding branch, which assumes an `ap_fixed`-style `width` and bit indexing. The candidate uses a C++11-compatible class-template specialization so Average returns zero without instantiating the max branch; existing fixed-point Max behavior is retained.

A focused C++ compile/run test covers float and double Average, fixed-point Average, signed fixed-point Max and unsigned fixed-point Max. The same test failed to compile against the baseline and passed against the candidate using Vitis simulation headers. The test skips if `g++` or `HLS4ML_AP_TYPES` is unavailable.

With this change combined locally with the separately branched missing-unquantized-weight guard and agent-assisted ONNX graph transformations, hls4ml generated and compiled the full related FP32 RF model; host C simulation agreed with the original ONNX top-1 on 220/220 inputs and had maximum absolute score error 5.7220458984375e-6. This integration result requires both fixes and layout/op transformations; it is not a pure application of this branch alone, not RTL validation, and not proof for other pooling modes. Max pooling of built-in float types is outside this change.

Same-model Vitis HLS synthesis for xc7z020 at requested 40 ns has been queued. It has no completed RTL, resource or physical timing result yet. Artifacts are in remote `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/`. No PR has been opened.
