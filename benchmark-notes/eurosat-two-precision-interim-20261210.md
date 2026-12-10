# EuroSAT ResNet-18 paired precision: interim results

Full-model hls4ml native C simulation, compared against CPU FP32 logits, for the same 10 class-balanced held-out input images. Both runs remain in progress; these are partial results, not RTL, hardware latency, resource utilization, or dataset accuracy. The 32-bit change applies to 25 selected typedefs; other precisions remain unchanged.

| Input index in experiment | CPU class | fixed<24,12> class | fixed<24,12> max absolute logit error | selected fixed<32,12> class | selected fixed<32,12> max absolute logit error |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 4 | 4.86559056 | 0 | 0.00236017 |
| 1 | 1 | 1 | 1.54463183 | 1 | 0.00810918 |

The 24-bit run has four of ten outputs and the 32-bit run two of ten as of this snapshot. Wider precision improves these two examples, but does not establish general accuracy or a feasible implementation. Results derive from `tb_data/csim_results.log` and the paired `tb_output_predictions.dat` under the respective `ten_class_real_retry_20261210` and `ten_class_precision32_20261210` directories in the experiment workspace.
