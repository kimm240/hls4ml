# ResNet-50 fixed-point precision: one shared input

On the same COCO image and same text input/reference files, hls4ml full-model C simulation completed for two builds. Both use the pretrained model, but the fixed32 experiment widens 57 selected typedefs; this is not a claim that every variable is 32-bit.

| Value | FP32 ONNX | fixed24 C simulation | partially widened fixed32 C simulation |
| --- | --- | --- | --- |
| top-1 | 937 | 937 | 937 |
| top-5 | 937, 962, 943, 790, 948 | 937, 962, 943, 790, 935 | 937, 962, 943, 790, 948 |
| max absolute error vs FP32 | — | 0.72815 | 0.00565 |
| mean absolute error vs FP32 | — | 0.08146 | 0.000694 |
| C simulation wall, s | — | 1657.34 | 1537.18 |

Input and FP32 reference files were verified byte-identical across both runs. Maximum and mean differences between the two HLS score vectors were 0.724156 and 0.080845. These numbers derive from saved text files and are subject to their decimal precision. Executables were prebuilt; Csim durations exclude code generation and compilation, use a shared CPU host, and are not FPGA latencies.

This single image has no ImageNet ground-truth label: equal top-1 does not prove either accuracy or numerical equivalence over other inputs. No FPGA or RTL simulation ran for this comparison. Source results: `resnet50_comparison/hls4ml_coco_first_fixed24_compare_20261211/result.json` and `resnet50_comparison/hls4ml_coco4_fixed32_csim_20261211/result.json` on the experiment PC. Subsequent images are still being simulated for the fixed32 configuration.
