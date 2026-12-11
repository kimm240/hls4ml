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

## Firmware source audit

A SHA-256 comparison found 297 byte-identical firmware files and one changed file, `defines.h`, with no files unique to either tree. Exactly 57 typedefs changed from `ap_fixed<24,12>` to `ap_fixed<32,12>`: the integer-width parameter remains 12 while fractional width increases from 12 to 20 bits. This makes fractional precision a plausible contributor to the observed difference, but the experiment does not isolate individual typedefs, rounding effects, build environments or other downstream effects. It does not establish one layer as the cause. See `precision_source_audit.py` and `precision_source_audit.json`; source trees and executables are only present on the experiment PC. The audit covers firmware files, not complete build environments.

## Additional inputs queued

The remaining three fixed24 CPU simulations were queued sequentially using the fixed32 experiment's identical input and reference files. The first launch exited with signal 11 after 0.57 s under the default stack limit; the process was restarted with unlimited stack, matching the earlier successful Csim, and a 6 GiB child address-space limit. The retry was observed live on image 2; no result is claimed yet. It waits for future fixed32 inputs and available memory. See `fixed24_additional_run.py` and `fixed24_stack_failure.json`.

## Second shared input

The second fixed24 input completed in 1,757.04 s of shared-host prebuilt C simulation; its input file is byte-identical to the fixed32 case. Both have FP32-matching top-1 353. The FP32 and fixed32 top-5 ordering is [353, 352, 340, 368, 374], while fixed24 is [353, 352, 133, 82, 86]. Fixed24 maximum and mean absolute score errors against FP32 were 1.00963 and 0.13976; fixed32's were 0.00560034 and 0.00131536. The two simulated score vectors differed by up to 1.00439, mean 0.13855. This remains a two-image unlabeled CPU numerical study, not an accuracy, hardware or performance conclusion; later fixed24 cases are running. See `fixed24-second-case-snapshot.json`.

## Three-image paired audit

The third shared image completed. Across all three completed fixed24/fixed32 pairs, both top-1 predictions agree with FP32, but fixed24's top-5 ordering differs on all three. For image 000000000030.jpg, FP32/fixed32 top-5 is [883, 716, 94, 738, 708], while fixed24 is [883, 94, 716, 738, 448]. Fixed24 max absolute score error was 0.98915 and fixed32 error was 0.00609642. Byte-identical input/reference files and output hashes were checked for all pairs in `paired_precision_audit.py` / `.json`. The fourth fixed24 case remains in progress. Three unlabeled CPU C simulations do not establish accuracy, FPGA latency or resource use.
