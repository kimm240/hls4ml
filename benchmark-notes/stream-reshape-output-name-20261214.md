# Experimental stream Reshape output-name fix

The ONNX-derived RF model's streaming conversion failed with `KeyError('Reshape_0')` because the reshape-to-repack pass indexed an attribute using the layer name even when the registered output tensor had a different name. The candidate retrieves the input and replacement output variables through the existing layer API and preserves the previous output type assignment.

A focused regression test using different layer and output names failed on the baseline and passed with the candidate. In an isolated integration worktree combining this candidate with the separately tested missing-unquantized-weight guard and Vitis float AveragePool fix, the full related FP32 RF model generated streaming C++, compiled on the host, and matched ONNX top-1 on 220/220 inputs (maximum absolute score error 3.814697265625e-6). That is host C simulation; RTL and FPGA execution remain unverified.

This branch is based on `fix/onnx-initializer-wiring`. The RF model also needed shape/layout/Gemm adaptations and other candidate fixes; the integration result is not attributable to this change alone. Broader multi-output and type-metadata behavior requires review. Local experiment artifacts: `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/`. No PR has been opened.
