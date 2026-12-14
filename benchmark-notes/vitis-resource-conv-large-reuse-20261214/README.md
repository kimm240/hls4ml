# Vitis resource convolution: reuse factor above input width

In the Vitis resource Conv2D implementation, the loop indexes a window buffer using the reuse-loop index. When reuse factor exceeds the input width of the corresponding matrix operation, that index can exceed the window buffer. The patch maps each flattened weight index to its input and output index for this case and leaves the existing path for smaller reuse factors.

The standalone C++ test uses single-pixel windows and deterministic float data. On the tested host with Vitis 2024.2 headers, unmodified code passed (NI, NO, RF) = (6,8,3) and (6,8,6), and failed (6,8,12), (6,8,48), (24,8,48). The candidate passed all five. The baseline failures involve out-of-bounds access and their numerical values are undefined. The test is a standalone experiment, not yet integrated into the upstream pytest suite; it requires generated hls4ml Vitis firmware headers and AMD HLS C++ headers.

An agent-adapted FP32 RF model also matched ONNX top-1 for 220/220 inputs after the candidate, maximum score difference 5.7220458984375e-6. This full-model host experiment additionally used separate unquantized-weight and float-average-pooling fixes, and is not an unmodified raw-ONNX conversion. The result JSON records the run; model and data are local artifacts.

No RTL co-simulation, HLS synthesis, timing, or resource comparison has been completed for this patch. The division/modulo logic may affect synthesis and must be measured. More shapes, data types, padding, and backend configurations need tests before an upstream contribution.
