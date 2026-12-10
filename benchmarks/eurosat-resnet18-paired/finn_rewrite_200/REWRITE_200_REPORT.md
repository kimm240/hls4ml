# EuroSAT ResNet-18 per-channel QONNX rewrite: 200-image CPU evaluation

This evaluates CPU graph rewriting, not FPGA, RTL, the downstream pooling rewrite, DPU or end-to-end runtime. The subset is 200 class-balanced images.

- Samples: 200
- Fake-quant correct: 190
- Before rewrite correct: 190
- After rewrite correct: 190
- Top-1 agreement before/after: 1.000000
- Top-1 agreement fake-quant/after: 1.000000
- Max / mean absolute logit error before vs after: 0.0467290878 / 0.00511749741
- Elapsed wall: 4631.66 s on the concurrently loaded host

Raw data: rewrite_200_result.json, rewrite_200_outputs.npz. IDs are compared to the existing held-out fake-quant subset.
