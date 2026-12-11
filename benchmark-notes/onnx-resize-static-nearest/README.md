# Static nearest ONNX Resize

The YOLOv5n graph uses ONNX Resize with omitted ROI and scales, a static sizes initializer, nearest mode, asymmetric coordinates, floor rounding and 2x spatial upsampling. This branch lowers this specific rank-four pattern to NCHW→NHWC transpose, the existing nearest resize kernel, and NHWC→NCHW transpose. It leaves the original ONNX model untouched. Unsupported resize modes, coordinates, nondefault axes/antialias/aspect policy, channel changes and non-2x spatial sizes are rejected for this pattern.

For a small distinct-valued NCHW model, Vitis backend generated HLS code in both io_parallel and io_stream modes and C simulation matched ONNX Runtime exactly at the test's fixed-point precision. Five unsupported variants were rejected. The exact published parser passed 13 tests covering this resize, multi-input Concat, and unnamed nodes. These are C simulations, not RTL cosimulation, FPGA timing, or whole-model results.

On the earlier YOLO channels-last conversion, the parser now produced 434 layer configurations, but that converted graph had an independently identified QONNX layout correctness error. A new full conversion with the QONNX fork guard is running, with three-head numerical verification and a parser retry queued. Neither full YOLO numerical correctness nor HLS synthesis is established.
