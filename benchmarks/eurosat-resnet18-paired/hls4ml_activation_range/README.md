# FP32 activation-range diagnostic for hls4ml

This records intermediate outputs from the original FP32 ONNX model, for the
same three held-out images used in the C simulation comparison. For index 79,
the first convolution ranges from -50.0434 to 48.1988; its ReLU output reaches
48.1988, and 0.0012% of first ReLU outputs are at least 32. The generated HLS
uses ap_fixed<41,21> for the first convolution result, but casts its ReLU
result to ap_fixed<16,6>, whose range is [-32, 32 - 2^-10].

This identifies an overflow-risk location and precision configuration worth
testing. It does not show the actual HLS activation or prove that overflow
caused the final classification mismatch. The range data uses the FP32 model,
not an instrumented fixed-point model; previous errors and rounding can alter
the values. See ranges.json for all selected operator outputs and sample IDs.

Run from the original workspace, with the script placed at
models/eurosat_resnet18/hls4ml/activation_range/. It requires model.onnx,
test_subset.npz, ONNX Runtime and NumPy. No RTL, FPGA or board evaluation.
