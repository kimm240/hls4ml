# Vitis AI RF equalization and bias-correction options

This is a paired experiment on the same small RF ResNet checkpoint, 1,100 training-only calibration inputs and 220 RadioML dataset test inputs used in `RF_VITIS_CALIBRATION_EXPERIMENT.md`. Vitis AI 3.5 DPU INT8 default options enable cross-layer equalization (CLE) and bias correction. These rows use separate fresh quantizer processes and save their configurations, logits and exported models locally.

| CLE | Bias correction | Fake-quant correct / 220 | Top-1 agreement with FP32 | Full output equality to default |
|---|---|---:|---:|---|
| on | on | 48 | 118 | baseline |
| off | on | 48 | 118 | 2,420 / 2,420 equal |
| on | off | 45 | 115 | not equal; max logit difference 0.203125 |
| off | off | 45 | 115 | not equal; max logit difference 0.203125 |

On these inputs the two bias-correction-off variants produced exactly equal logits to each other. This does not establish that CLE has no effect for other models or datasets, or that bias correction universally improves accuracy. The small 3/220 difference is exploratory; the test split was monitored during training and used for this option comparison. FP32 was correct on 63/220. One sample per modulation/SNR stratum is insufficient for strong generalization claims.

All three alternative xmodels exported and compiled for ZCU104 DPUCZDX8G_ISA1_B4096. Each compiled graph has 3 DPU, 3 CPU and 1 user partitions; residual and mean operations include CPU fallback. These are graph compiler outputs. No DPU execution, FPGA timing, CPU–FPGA transfer or board accuracy was measured. Different option settings may alter quantized weights/activations, so these are not bit-identical across all rows.

Scripts and raw results are in `experiments/rf/calibration/`; data, checkpoint and Vitis AI Docker image are local prerequisites. `transform_comparison_result.json` records exact pairwise-to-baseline output checks, per-variant hashes and partition counts; the individual partition files identify operations. No PR was opened.
