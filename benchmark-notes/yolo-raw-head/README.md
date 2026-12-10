# YOLO decoded output quantization diagnosis

The Vitis AI PyTorch fake-quantized original YOLOv5n produced mAP50–95 of 0 on the 96-image evaluation subset after calibrating on 32 different COCO128 images. Both subsets come from COCO train2017 and are not independent of pretraining. This is CPU fake quant, not DPU execution.

On one evaluation image, FP32 pre-NMS objectness ranged up to 0.719 with 52 NMS candidates, while fake-quant objectness was identically zero and yielded no NMS candidates. The quantization configuration assigns `[8,-3]` to four decoded-output concatenation nodes: an 8-bit fixed-point step of 8. Those tensors combine pixel-scale box coordinates with confidence values in [0,1], so the common scale is a plausible cause of lost confidence. In a separate one-image diagnostic only, manually changing those four concat configurations to `[16,5]` restored nonzero objectness (maximum 0.8125) and 12 NMS candidates. That modification is not shown to be supported on the DPU and is not an end-to-end accuracy fix.

A distinct experiment removes box decoding and mixed-scale output concatenation from the quantized graph: the model returns three raw heads, and the CPU applies the original sigmoid, grid/anchor decode and NMS. Before quantization its first input matched the original decoded output exactly. The 32-image calibration and 96-image fake-quant evaluation are running. This CPU decode partition is a graph/interface change; RTL, DPU runtime, transfer overhead and device support remain unverified.

## Raw head plus CPU decode: 96-image fake-quant result

The 32 calibration and 96 evaluation filenames were checked to be identical to the earlier decoded-output experiment's respective splits. On the 96 images, the unchanged original FP32 model had mAP50 0.5587 and mAP50–95 0.3620. The earlier decoded-output fake-quant path had mAP50–95 0.0. Quantizing only the three raw heads and decoding on CPU produced mAP50 0.5127 and mAP50–95 0.3127. This is a meaningful improvement for this CPU fake-quant experiment, but is not DPU inference, hardware accuracy or independent held-out validation. The CPU decode's pre-quant output matched the unmodified decoder exactly for one calibration input. The compiled DPU partition and interface still require validation.

The calibrated raw-head graph also compiled for ZCU104 DPUCZDX8G B4096 in 13.54 s on the shared host. The compiled graph has 56 DPU, 60 CPU and 1 USER partitions; all 57 SiLU operations remain on CPU. Its three raw output tensor shapes are `[1,3,80,80,85]`, `[1,3,40,40,85]`, and `[1,3,20,20,85]`. CPU decode is implemented in the fake-quant evaluation script, but a deployable DPU runner, transfer plumbing, quantized DPU-to-CPU interface verification, device execution, actual system latency and resource costs remain unmeasured. Compiler partition counts are not cycle-accurate performance.

## Partial approximation with raw heads

Replacing the last 16 SiLUs with hard-swish changes the model while preserving weights. With the same 32 calibration and 96 evaluation filenames, its FP32 CPU mAP50 / mAP50–95 were 0.5586 / 0.3524, and raw-head CPU fake quant followed by CPU decode gave 0.5254 / 0.3187. Its ZCU104 DPU compile produced 41 DPU, 44 CPU and 1 USER partitions, versus the unchanged model's 56/60/1 raw-head partitions. The unquantized split decoder matched that approximate model exactly on one calibration input. Both are small training-domain evaluations, and the candidate selection involved exploratory images; neither proves dataset generalization. No graph has been run on DPU or checked at the compiled raw-output interface, and there is no actual transfer or end-to-end latency measurement. Last32 and all57 experiments remain queued/running.

The last32 approximate-activation raw-head variant also completed the identical 32-calibration/96-evaluation split. FP32 mAP50–95 was 0.2817; CPU fake quant plus CPU decode gave 0.2535. The calibrated graph compiled to 26 DPU, 28 CPU and 1 USER partitions. The original raw-head and last16 variants remain 0.3127 and 0.3187 fake-quant mAP50–95, with 56/60 and 41/44 DPU/CPU partitions respectively. Approximate variants alter the model, and these are not independent held-out or DPU results. All57 evaluation is still running.

## Completed raw-head variants

All variants use the same original weights, three raw quantized heads plus CPU decode, the same 32-image calibration set and 96-image evaluation set from COCO128 train2017, and the same ZCU104 B4096 DPU compilation target. Approximation changes the model's activation function and the evaluated data are not independent of pretraining. The comparison is CPU fake-quant metrics plus compiler partition counts, not compiled DPU inference or latency.

| SiLUs approximated | FP32 CPU mAP50–95 | Fake-quant CPU mAP50–95 | DPU / CPU / USER partitions |
|---|---:|---:|---:|
| 0 | 0.3620 | 0.3127 | 56 / 60 / 1 |
| last 16 | 0.3524 | 0.3187 | 41 / 44 / 1 |
| last 32 | 0.2817 | 0.2535 | 26 / 28 / 1 |
| all 57 | 0.2336 | 0.2155 | 1 / 3 / 1 |

The external CPU decode is in addition to compiled graph CPU partitions. Partition counts are not proportional to runtime, and the quantized raw-output interface, communication cost and actual device behavior remain unverified. More representative held-out evaluation and potentially retraining are required before deciding that any approximation is acceptable.

## Raw-head interface metadata and CPU-only reconstruction

The compiled all57 approximation's single DPU subgraph declares signed INT8 NHWC head outputs `[1,80,80,255]`, `[1,40,40,255]`, and `[1,20,20,255]` with fix points 2, 3, and 3 respectively. The graph also contains three CPU subgraphs producing float32 `[1,3,H,W,85]` heads, after which the separate CPU box decode runs. XIR root outputs appear in different orders across model variants, so their order must be determined from tensor metadata, not assumed from a particular model. The root subgraph reports no input tensor because a USER subgraph owns the graph input; that USER boundary is `[1,640,640,3]` signed INT8, fix point 6. See `xmodel-interface-summary.json` for names and graph hashes.

For the all57 model, hooks on the CPU fake-quantized head convolutions supplied synthetic boundary values, packed them as INT8 NHWC using the metadata's fix points, then dequantized and reshaped them to `[1,3,H,W,85]`. All 205,632,000 checked values across the same 96 evaluation images matched the fake-quantized raw-head outputs exactly. This validates the packing/reshape hypothesis for those CPU-produced values and this model, not DPU numerical equivalence, actual hardware buffer contents, runtime API behavior, rounding at device input, or transfer timing.
