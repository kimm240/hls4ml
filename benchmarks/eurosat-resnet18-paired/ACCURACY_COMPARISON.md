# EuroSAT ResNet-18 paired CPU accuracy smoke comparison

Same weights, preprocessed images, and selected held-out rows; different quantization schemes. Dataset is class-balanced by construction. Wilson intervals are a rough binomial reference only: this stratified sample is not iid, so they are not a calibrated confidence interval for the dataset. Fake quant is not FPGA execution.

| Path | Correct / 200 | Accuracy | Approx. binomial interval | Prediction agreement with FP32 |
| --- | ---: | ---: | ---: | ---: |
| FP32 ONNX CPU | 190 | 95.0% | 91.0%-97.3% | 100.0% |
| Brevitas 8-bit fake quant | 155 | 77.5% | 71.2%-82.7% | 78.5% |
| Vitis AI fake quant | 176 | 88.0% | 82.8%-91.8% | 85.0% |
| Brevitas 8-bit per-channel fake quant | 190 | 95.0% | 91.0%-97.3% | 95.0% |

Per-class values, row identifiers, input hashes and raw outputs are in accuracy_comparison.json, dataset_evaluation.json and the NPZ files. 100 validation samples are distinct from the 200 test samples. CPU timing was measured on the remote x86 host during concurrent builds; it is not a Zynq CPU or FPGA timing.

DPU compilation and FINN build results are tracked separately; no latency or resource comparison is implied by this table.
