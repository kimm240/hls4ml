# ResNet-50 fixed-point diagnostic on one satellite patch

This diagnostic compares the same ImageNet-pretrained ResNet-50 and the same CloudSEN12 exploratory RGB patch (sample 2). The 32×32 patch was resized bilinearly to 224×224 and normalized using ImageNet mean and standard deviation. This is an out-of-distribution input for the ImageNet classifier; the ImageNet class is not a cloud-detection label. It is a numerical diagnostic, not an accuracy study.

| C simulation configuration | CPU top-1 | HLS top-1 | Max absolute logit error | Mean absolute logit error | Wall time |
|---|---:|---:|---:|---:|---:|
| Baseline, selected types fixed<24,12> | 293 | 80 | 2.0870818615 | 0.2926906032 | 1768.85 s |
| Diagnostic, same 57 typedefs fixed<32,12> | 293 | 293 | 0.0096591 | 0.00137493 | 1606.02 s |

The 57 replacements increase fractional precision from 12 to 20 bits and preserve the 12-bit integer width. Other types are unchanged. The result shows that this precision change corrected the observed top-1 disagreement on this single input; it does not establish accuracy over a dataset, full-model hardware correctness, FPGA latency or resource utilization. The wall times include HLS C-simulation tool overhead and are not inference timings.

The exact local scripts and outputs are under `/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/`: `run_real_satellite_fixed24.py`, `run_real_satellite_fixed32.py`, and the corresponding `hls4ml_real_satellite_fixed24_20261210/result.json` and `hls4ml_real_satellite_fixed32_diagnostic_20261210/result.json`. The input patch and generated firmware are local prerequisites. The script for the 32-bit run is copied alongside this report for inspection; it uses those explicit local paths.
