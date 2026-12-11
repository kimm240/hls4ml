# YOLOv5n raw-head QONNX fork-fix verification

One real COCO image; full YOLOv5n backbone and three raw detection heads; CPU decode and NMS excluded. Same original extracted ONNX weights; CPU numerical test, not FPGA inference or dataset accuracy.

Fixed graph SHA-256: 78da3ddab3b3c620f9da06f9be8f23b37dfd95f45bbd26ecac6a5c09e998d1e0

| Output | Values | Maximum absolute error | Mean absolute error |
|---|---:|---:|---:|
| Conv_46_out0 | 1,632,000 | 1.62124634e-05 | 1.50730909e-06 |
| Conv_53_out0 | 408,000 | 1.43051147e-05 | 1.43947557e-06 |
| Conv_59_out0 | 102,000 | 1.57356262e-05 | 1.59029616e-06 |

All 2,142,000 output values passed numpy allclose with rtol=1e-4 and atol=1e-4. QONNX execution wall 0.978 s was one pinned-CPU check, not an inference latency benchmark.

The bounded channels-last conversion command took 1,959.513 s wall, 1,933.742 s child user CPU and 26.137 s system CPU under shared load. hls4ml config parsing completed with 377 layer configurations; the timed command was 0.322 s wall. These are stage times, not independent agent development time.

The verified graph was lowered into a 356-layer hls4ml model graph (5.157 s timed command wall) and HLS C++ source was written (10.111 s timed command wall including graph reconstruction; 5.098 s source write). These timings overlap in work and must not be summed as a serial pipeline. The graph retains all three raw outputs. Host compilation succeeded in 78.695 s for this configuration. A separate capped fixed<32,16> configuration wrote source in 10.531 s including graph reconstruction and compiled in 15.062 s; both are loaded-host command wall times. In generated defines.h, 159 of 396 parsed arbitrary-precision type declarations exceed 1,024 bits, with maximum 2,043 bits; a separately queued max fixed<32,16> alternative may change numerical accuracy and must be validated. The original capped C simulation aborted at an unsupported padded MaxPool; a separate experimental pool fix was then used. No full RTL, FPGA synthesis, resources, board latency or model accuracy is established. QONNX checks one image only.

All 396 parsed arbitrary-precision declarations in the capped variant have width at most 32 bits. The capped configuration preserves the same graph and weights but changes fixed-point precision. A one-real-image full raw-head C simulation completed with the experimental pool fix (39.209 s command wall). The three head maximum absolute errors versus FP32 were 5.3844, 5.5053, and 8.5859; all failed rtol=atol=1e-3. The result is a correctness mismatch, not a passing model or FPGA latency. Selected-layer tracing is in progress to identify the source.
