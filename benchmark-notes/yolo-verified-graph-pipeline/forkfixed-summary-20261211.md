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

The hls4ml full-model graph generation is queued behind a 24 GiB MemAvailable threshold. No HLS C simulation, full RTL, FPGA synthesis, resources, board latency or model accuracy is established by this result. QONNX checks one image only.
