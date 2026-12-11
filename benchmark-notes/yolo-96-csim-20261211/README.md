# YOLOv5n same-96-image FP32 vs hls4ml C simulation

The original FP32 ONNX model and the hls4ml-generated full raw-head C++ were evaluated on the same 96 COCO128 **training-subset** images. Both use CPU decoding and class-aware NMS; the raw-head graph does not include those steps. The HLS path uses default fixed<32,12>, maximum fixed<64,32>, and an 8,192-entry fixed<24,2> sigmoid table. It includes the documented experimental MaxPool fix.

| Metric | FP32 ONNX on CPU | hls4ml host C simulation |
|---|---:|---:|
| mAP50 | 0.5587249004 | 0.5585732359 |
| mAP50–95 | 0.3620322117 | 0.3623242576 |
| Precision | 0.6821682363 | 0.7038092558 |
| Recall | 0.4810246340 | 0.4796159447 |

This is a small non-held-out sample, not a generalization claim. The 96-image evaluation command ran 13,633.72 s under concurrent load; one HLS output was cached from the separate smoke run. The audit combines the smoke timing and 95 new timings: all 96 distinct uncached HLS host C-simulation calls had median 142.15 s, min 136.99 s and max 152.91 s excluding CPU pre/postprocessing. FP32 evaluation wall was 6.70 s in that run. These are host software timings with different execution and cache boundaries; **none is FPGA inference latency**. Full model RTL co-simulation, synthesis, board performance and timing closure remain unproven.

The exact selected image names, per-frame input hashes, metrics, generated library hash and timing audit are in `result_96_audited.json`. The separate smoke result is included because its cached timing is needed for the 96-frame timing summary. Evaluation scripts depend on the original workspace, model and data, which are not bundled. No PR was sent.

The per-class AP@0.5:0.95 was subsequently re-evaluated using all 96 cached HLS outputs; both paths exactly reproduced the aggregate precision, recall and mAP metrics above. Across 70 classes with labels, the largest absolute AP change was skateboard: 0.39149 to 0.41157, based on five labeled objects. Book was 0.09875 to 0.09436 with 28 labels. Small class counts make individual AP values unstable; this is not per-class AP50 or held-out accuracy. See `class_comparison.json` and `evaluate_perclass.py`.
