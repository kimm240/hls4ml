# EuroSAT ResNet-18 paired precision: interim results

Full-model hls4ml native C simulation, compared against CPU FP32 logits, for the same 10 class-balanced held-out input images. Both runs remain in progress; these are partial results, not RTL, hardware latency, resource utilization, or dataset accuracy. The 32-bit change applies to 25 selected typedefs; other precisions remain unchanged.

| Input index in experiment | CPU class | fixed<24,12> class | fixed<24,12> max absolute logit error | selected fixed<32,12> class | selected fixed<32,12> max absolute logit error |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 4 | 4.86559056 | 0 | 0.00236017 |
| 1 | 1 | 1 | 1.54463183 | 1 | 0.00810918 |

The 24-bit run has four of ten outputs and the 32-bit run two of ten as of this snapshot. Wider precision improves these two examples, but does not establish general accuracy or a feasible implementation. Results derive from `tb_data/csim_results.log` and the paired `tb_output_predictions.dat` under the respective `ten_class_real_retry_20261210` and `ten_class_precision32_20261210` directories in the experiment workspace.

## Later interim snapshot

The baseline has now produced 5/10 images; the wider selected-type run has produced 3/10. For the third image, both CPU and both C-simulation variants select class 2; maximum absolute logit error is 4.10721484 with fixed<24,12> and 0.01591484 with the selected fixed<32,12> types. Both runs remain in progress. These examples are not a dataset-level accuracy result or an RTL/resource measurement.

## Fourth paired image

The fixed<24,12> run has now produced 7/10 images and the selected fixed<32,12> run 4/10. On the fourth image, both simulations and CPU select class 3. The maximum absolute logit error is 3.18129048 for fixed<24,12> and 0.015507927 for the wider selected types. This remains a partial native C-simulation snapshot; do not treat it as a dataset-level accuracy result or an RTL/resource measurement.

## Fifth paired image

The fixed<24,12> run has produced 7/10 images and the selected fixed<32,12> run 5/10. On image 5, both C-simulation variants and CPU select class 4; maximum absolute logit errors are 0.88691655 and 0.026405943 respectively. The runs are still in progress, and five images do not establish dataset-level accuracy or hardware performance.

## Completed ten-image 24-bit run

All ten `fixed<24,12>` full-model native C simulations finished successfully in 7,766.42 s wall time on the shared host. HLS predicted `[4,1,2,3,4,5,6,7,3,9]`; FP32 CPU predicted `[0,1,2,3,4,5,6,7,3,9]` for labels `[0,1,2,3,4,5,6,7,8,9]`. HLS agrees with CPU on 9/10 images; label correctness is 8/10 for HLS and 9/10 for CPU. Maximum absolute logit error is 4.86559; mean absolute error across logits is 0.86287. This ten-image class-balanced smoke subset is not a dataset accuracy estimate or RTL simulation; wall time is not FPGA inference latency. Wider selected-type simulation remains in progress. Full details are in `eurosat-ten-class-24bit-result.json`.
