# Vitis AI RF calibration-size experiment

The same small RF ResNet checkpoint and the same 220 RadioML dataset test signals were used in all rows. Calibration samples are taken only from the seeded training portion of each modulation/SNR stratum: the existing baseline uses the first training sample, and the two new runs use the first 5 or first 20. The selection and absence of overlap with test index 80 were reconstructed and checked. All three use the Vitis AI 3.5 DPU INT8 default quantization configuration.

| Training calibration samples | Vitis AI fake-quant correct / 220 | Agreement with FP32 / 220 | Export / ZCU104 compile |
|---:|---:|---:|---|
| 220 | 44 | 117 | Previous xmodel compiled |
| 1,100 | 48 | 118 | Exported; compiled successfully |
| 4,400 | 49 | 118 | Exported; compiled successfully |

FP32 ONNX Runtime was correct on 63/220; a separately quantized FINN integer reference was correct on 61/220. The Vitis AI numbers are PyTorch NNDCT fake-quant **CPU simulation**, not xmodel/DPU execution, RTL or board measurements. Both newly compiled xmodels contain 3 DPU, 3 CPU and 1 user partition; residual and mean operations include CPU fallback. The DPU is a shared accelerator, not a model-specific FPGA resource allocation. Hardware fingerprint compatibility, actual runtime accuracy, transfers and latency have not been tested.

The 1,100 and 4,400 calibrations took 10.04 and 42.78 seconds respectively on the shared host, using one PyTorch thread and including quantizer initialization. The earlier 220 calibration used four threads and took 1.75 seconds; these wall times have different host settings and are not directly controlled scaling measurements or agent development times.

This is exploratory: the test split was evaluated after every training epoch and was also used to inspect these configuration outcomes. One signal per class/SNR stratum and a 4–5 signal difference cannot establish general accuracy improvement. A separate untouched dataset is required for a final generalization claim. The learned model is weak on these signals, even in FP32.

An alternative experiment requested activation/input calibration statistics `max`, `mean`, and `median`; Vitis AI 3.5 rejected each configuration because this DPU INT mode supports only the modal activation statistic. The first experiment wrapper caught ordinary exceptions but not the tool's `SystemExit`, leaving three stale `running` records; those were corrected to `rejected` using the process/log evidence, and the saved runner now records that exit. No non-modal quantized model was produced.

The model, dataset, and Vitis AI Docker image are local prerequisites. Scripts and raw summaries are under `experiments/rf/calibration/`; they retain benchmark-host paths. The full per-class and per-SNR summaries, compiled xmodel checksums and partition counts are in `comparison_result.json`. No raw user dataset is included.
