# EuroSAT first convolution with compact buffer indexing

The generated first-layer buffer code enumerated 12,544 positions and was
53 MB by itself. A diagnostic-specific compact formula replaced only that
buffer-index enumeration. The verification script exhaustively checked each
of 1,843,968 source/zero assignments and every partition/index exactly once
against the enumerated generated header. All index mappings matched.

Using the remaining generated hls4ml convolution code and fixed-point types,
the compact diagnostic compiled with GCC -O1 in 3.09 seconds and ran in
0.23 seconds on a loaded host. For one real image, the 802,816 first-conv
outputs differed from the FP32 ONNX reference by max absolute 0.20157 and
mean absolute 0.15724. This is first-layer C++ diagnostic evidence, not a
full-model, RTL or FPGA result. The original expanded-source compile remains
in progress, so direct numerical comparison with that exact binary is pending.

A separate FP32 PyTorch emulation with floor-quantized inputs, weights and
biases differed from the compact HLS output by max 0.32254 and mean 0.01388.
It is not a bit-accurate oracle; these data do not establish the cause of
either discrepancy. The explicit formula is tailored to this fixed shape
and is not proposed as a general codegen patch.

The scripts depend on the original generated hls4ml firmware, first-layer
fixture, model, weights and Vitis headers. The 53 MB enumerated source and
fixture are not bundled. Recreate the enumerated file with the adjacent
hls4ml_first_layer_minimal/prepare_minimal.py before running the verification.

## Original enumerated-buffer C++ comparison

The original extracted 53 MB enumerated buffer compiled using Vitis clang
in 338.32 seconds and ran in 73.76 seconds on the loaded host. Its first-layer
output matched the compact-buffer GCC output exactly for all 802,816 values
of the same one image. The generated buffer index mapping was also checked
exhaustively. This supports equivalence for the tested execution, not a proof
of all arithmetic inputs, a full-model result or RTL behavior.

After this validation, the redundant full-header GCC first-layer compilation
was stopped deliberately to free host memory for the queued full-model test.
It was not reported as a completed GCC compile. Build times use different
compilers, optimization settings and source size, and are not a controlled
compiler benchmark.

## Comparison using actual fixed-point inputs and parameters

The diagnostic dumps the actual ap_fixed<16,6> input, weight and bias values
used by the generated C++ test. A PyTorch FP32 convolution using those dumped
values agrees with the C++ output on one image to maximum absolute 1.34e-5
and mean 7.70e-8. This supports first-layer arithmetic agreement for that
sample, while the difference from the original FP32 model remains 0.157 mean
absolute. It is not a bit-exact PyTorch accumulator or a full-model test.

An earlier direct-floor approximation differed in 387 of 9408 weights by one
LSB. All those original FP32 weights were tiny negatives with magnitude at
most 7.44e-12 and their decimal-loaded HLS values were zero. The generated
decimal text formatting/loading is consistent with that observation, but
the exact parsing mechanism has not been independently isolated. Using the
actual loaded values avoids attributing those differences to convolution.
