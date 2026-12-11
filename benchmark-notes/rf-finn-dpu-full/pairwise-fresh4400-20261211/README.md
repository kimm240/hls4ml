# RF per-input comparison: FINN board vs Vitis AI test mode

The same 4,400 RadioML2016a inputs were run again through Vitis AI 1.3 quantizer test mode on CPU. Individual predictions are now saved locally. Both Vitis AI runs exactly reproduced the previously recorded overall accuracy, FP32 agreement, maximum error and per-SNR aggregate results. FINN predictions come from the existing physical Zynq board output files.

| Vitis AI calibration | Same top-1 as FINN | Only FINN correct | Only Vitis AI correct | Both correct | Neither correct |
|---|---:|---:|---:|---:|---:|
| Default | 2,369 | 566 | 214 | 694 | 2,926 |
| Max-range | 2,874 | 359 | 276 | 901 | 2,864 |

Each column after top-1 agreement compares classification against the same label. The final four columns partition all 4,400 samples; both models may agree on an incorrect class. Vitis AI runs an equivalent Conv2D model with a different quantization scheme, and uses CPU test mode rather than a DPU. Data are from the same corpus as the training examples. The comparison is not a measurement of FPGA latency or generalization. Per-SNR agreement and input/prediction hashes are in `pairwise_result.json`; executable scripts require the original workspace, tools, models and data, which are not included. Individual prediction files remain in the remote workspace. No PR was sent.
