# YOLOv5n scalar-buffer host evaluation: 96 images

Completed 2026-12-14: same selected 96 COCO128 training-subset images, original FP32 ONNX CPU versus hls4ml-generated scalar-buffer C++ host inference with CPU ONNX decode and NMS. This is not an independent held-out accuracy study, HLS C/RTL co-simulation, FPGA inference, or a board latency measurement. Precision: default `fixed<32,12>`, max `fixed<64,32>`, sigmoid table 8192 `fixed<24,2>`; the ONNX reference is FP32. Model, weights, preprocessing, selection and the original scalar architecture are described in the associated synthesis retry notes.

| CPU evaluation | Precision | Recall | mAP50 | mAP50:95 |
|---|---:|---:|---:|---:|
| FP32 ONNX | 0.682168 | 0.481025 | 0.558725 | 0.362032 |
| Generated scalar-buffer host C++ | 0.703809 | 0.479616 | 0.558573 | 0.362324 |

All 96 images ran without HLS cache hits. The evaluation wrapper wall time was 17,718.63 s (user 17,709.56 s, system 2.19 s) under concurrent workloads. These host times include surrounding evaluation work and do not represent development time, build time, FPGA latency or an isolated CPU benchmark.

A separate post-completion comparison checked equal ordered filenames, 96 unique input-hash cache pairs and their library metadata, matching shapes and finite values. It found all 205,632,000 decoded values exactly equal between the original and scalar-buffer host variants (96/96 images, max absolute difference 0). Decode is CPU ONNX in both paths; this establishes equality only for the compared cached host outputs and inputs, not RTL correctness or general model equivalence.

Remote: `yolo/yolov5n_raw_heads_hls4ml_20261211/scalar_lut8192_same96_eval_20261214/`. SHA-256: `result_96.json` `44fa63838a98242b06b2368d3fe3542071499cc8d6219dda61d60459b4b57ecd`; `decoded_comparison.json` `a61e97b9157b5903c7b95d48219f03558ea49c008e235afbff330cc6db722bbd`; `compare_cached_after_completion.py` `f9d226a0bffe031511ac4551d27c022123f7a30fb9cc6651a1d6881a3604bfdc`. Scalar host library SHA-256 `6d8c585a9f25426e91a4315440ec32a26617aac9c3bbb35284522baeb3f58d84`; original host library `2ad074b44f1863c5f102be231574eb957378648aeac66ba3599990cc30648aec`. Full-model HLS synthesis and RTL validation remain separate queued tasks.
