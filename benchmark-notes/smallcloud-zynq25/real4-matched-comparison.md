# Same four real-image patches: model output comparison

These are 4 exploratory CloudSEN12-derived test ROIs, each 32×32; approximate preprocessing and model-training overlap are unknown. All 4096 pixels have valid labels, with counts [2618, 35, 1196, 247] across four classes. This very small and imbalanced sample is not a representative accuracy benchmark. Mean IoU is calculated over classes present in the union of truth and prediction.

| Existing host result | Pixel accuracy | Mean IoU | FP32 pixel agreement |
|---|---:|---:|---:|
| FP32 ONNX/PyTorch reference | 66.06% | 37.76% | 100% |
| hls4ml fixed<16,6> C simulation | 61.94% | 35.87% | 86.06% |
| hls4ml partially widened fixed<24,6> C simulation | 66.02% | 37.60% | 99.85% |
| Vitis AI fake quant, four separate real calibration ROIs | 69.41% | 39.03% | 85.91% |
| FINN QONNX fake quant, four separate real calibration ROIs | 62.72% | 35.39% | 81.98% |
| Vitis AI fake quant, synthetic calibration | 68.80% | 37.81% | 80.96% |
| FINN QONNX fake quant, synthetic calibration | 66.75% | 37.87% | 95.92% |

Different quantization and calibration explain why these are not identical numerical algorithms. Fake quant is host execution of quantized graphs, not compiled DPU or FINN FPGA execution; HLS entries are host C simulation, not RTL/FPGA. Higher accuracy in four patches is not evidence that quantization improves general model performance. See JSON for per-class IoU, confusion matrices and score errors. Recomputing these summaries from prior outputs took 0.168 s on a loaded host and is not inference time or agent development time.

The later looped serial HLS implementation is being run on all eight patches; a separate queued analysis will compare its results to labels once C simulation completes. No results from that later run are included above.
