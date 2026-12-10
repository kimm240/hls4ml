# Matched RF INT8 model: prediction quality on 220 signals

The same small two-block RF ResNet checkpoint and model-specific INT8 QONNX parameters were used for the FINN, direct HLS and direct RTL comparisons. RadioML2016.10a provides 20 SNR strata for each of 11 modulation classes. The run chooses one deterministic test signal per class/SNR stratum, for 220 examples. These are dataset signals; this experiment does not establish over-the-air measured performance.

| Path | Correct | Fraction |
|---|---:|---:|
| Original FP32 ONNX Runtime CPU | 63 / 220 | 28.64% |
| Quantized INT8 QONNX model | 61 / 220 | 27.73% |
| Quantized and FP32 top-1 agree | 180 / 220 | 81.82% |

The INT8 result here is the native integer/QONNX reference model, not a new FPGA accuracy measurement. FINN RTL was checked on three vectors; custom direct RTL was checked on these 220 inputs against the independently verified reference, so its output matches the INT8 prediction for this set. The hls4ml experimental route was checked on the same 220 with C simulation, not RTL. DPU results use another quantization and CPU partitioning and are not included in these numbers.

The per-class and per-SNR counts are in `experiments/rf/matched_integer_accuracy220.json` (20 signals per class; 11 per SNR). One example per stratum is insufficient for strong per-SNR conclusions. The full test split was evaluated after every training epoch, so this is not an untouched final evaluation; no claim of deployment-grade RF accuracy follows. Calibration selected the first of each seeded stratum's training samples while these test signals use index 80; the analysis reconstructed and verified the distinct selections. The FP32 outputs were independently recomputed through the ONNX Runtime model and matched the stored FP32 logits exactly. A shared output scale `8.708353398124588e-05` maps INT8 model outputs to FP32-logit scale; mean absolute logit error was 0.178764 and maximum 4.565979.

The model, dataset and selected arrays are local prerequisites, not redistributed in this branch. See `experiments/rf/analyze_rf_accuracy220.py` for the reconstruction and checks. These quality numbers and the earlier kernel latencies measure different things; a latency comparison does not imply useful RF classification accuracy.

## Vitis AI fake-quant recheck on the same signals

Re-running the separately quantized Vitis AI NNDCT PyTorch model in CPU test mode on the identical 220 samples gave **44/220 correct**, with 117/220 top-1 agreement against FP32 and 125/220 agreement with the FINN INT8 reference. This independently reproduced the prior saved Vitis AI aggregate counts. Per-class counts are in `experiments/rf/vitis_fakequant_accuracy220.json`; the recheck script is `recheck_vitis_rf.py`.

This is NNDCT fake-quantized CPU simulation, not the compiled DPU xmodel, RTL or board inference. FINN and Vitis AI use different quantization parameters and rounding/partition behavior; the observed prediction gap does not isolate DPU hardware accuracy. The CPU reference is the same FP32 checkpoint and sample selection. The dataset and training-test caveats above also apply. Quantization configuration, checkpoint and input samples are local prerequisites. No inference latency is inferred from this script's setup-inclusive elapsed time.
