# RF model comparison by signal-to-noise ratio

Same 4,400 RadioML2016a samples. FINN is physical-board integer inference; Vitis AI columns are quantizer test-mode CPU results using an equivalent Conv2D model and different quantization. Not DPU execution.

| SNR dB | N | FP32 correct | FINN board correct | Vitis AI default correct | Vitis AI max-range correct |
|---:|---:|---:|---:|---:|---:|
| -20 | 220 | 21 | 20 | 21 | 16 |
| -18 | 220 | 19 | 18 | 23 | 21 |
| -16 | 220 | 25 | 27 | 25 | 28 |
| -14 | 220 | 25 | 25 | 23 | 23 |
| -12 | 220 | 26 | 25 | 24 | 25 |
| -10 | 220 | 36 | 39 | 31 | 34 |
| -8 | 220 | 47 | 45 | 40 | 35 |
| -6 | 220 | 59 | 62 | 48 | 47 |
| -4 | 220 | 77 | 70 | 50 | 54 |
| -2 | 220 | 78 | 72 | 50 | 70 |
| 0 | 220 | 83 | 84 | 58 | 74 |
| 2 | 220 | 83 | 81 | 57 | 75 |
| 4 | 220 | 93 | 81 | 57 | 87 |
| 6 | 220 | 88 | 81 | 54 | 83 |
| 8 | 220 | 83 | 80 | 59 | 84 |
| 10 | 220 | 95 | 89 | 59 | 91 |
| 12 | 220 | 84 | 88 | 54 | 71 |
| 14 | 220 | 97 | 91 | 62 | 89 |
| 16 | 220 | 97 | 92 | 57 | 85 |
| 18 | 220 | 88 | 90 | 56 | 85 |
| Total | 4400 | 1304 | 1260 | 908 | 1177 |

Each SNR has 220 examples; data are from the same corpus as the training set. The original Vitis AI per-SNR reports did not retain individual predictions. Both modes were subsequently rerun and reproduced those aggregate results; see the sibling `pairwise-fresh4400-20261211` report for per-input agreement. See result.json for data hash and constraints.
