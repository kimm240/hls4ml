# Mixed W4 / W6 FINN analytical estimates and CPU checks

The two ResNet-50 variants use the same source checkpoint, calibration inputs, W8 endpoints, A8 activations, target xczu7ev-ffvc1156-2-e and FINN default folding; internal weights use W4 or W6 per channel. Both graphs have 200 dataflow operators and a separate input Transpose.

| Variant | FINN estimated BRAM18 | FINN estimated LUT | FINN estimated DSP | Estimated critical-path cycles |
| --- | ---: | ---: | ---: | ---: |
| W4 internal | 14,348 | 86,964 | 21 | 3,758,317,705 |
| W6 internal | 20,072 | 88,315 | 21 | 3,758,317,705 |

These figures are **analytical estimates**, not synthesis, placed/routed utilization or measured latency. At the requested 10 ns clock, the reported critical-path time is 37.58 seconds under the estimator's assumptions; this is not evidence that the implementation meets that clock. The target has 624 BRAM18 resources: the default-folding estimates greatly exceed that before including system overhead, so this unoptimized estimated architecture is implausible for the target. The estimator itself has known errors; a different memory architecture or folding could change results.

For one common input, executing each unspecialized hardware-operator graph on the CPU yielded all 1,000 scores exactly equal to its own pre-hardware QONNX graph, but both graphs still differed from their respective original Brevitas scores. This does not verify RTL or physical hardware. A 32-input CPU graph validation has been launched; labeled model accuracy has not been measured.

Stage records and report hashes are in `resnet50_comparison/finn/mixedpc_resource_cpu_summary_20261211/result.json` on the benchmark PC. Memory mode, interface, CPU partition, precision, clock and estimator limitations preclude treating these values as a fair whole-system benchmark against Vitis AI DPU or hls4ml. No PR.
