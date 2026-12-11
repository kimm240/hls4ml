# FINN BRAM estimate breakdown and lower activation-bit experiment

The existing unoptimized default-folding analytical reports indicate that the majority of the estimated BRAM18 comes from thresholding and matrix-vector units, not input padding or stream duplication:

| Model variant | Thresholding estimate | Matrix-vector estimate | Remaining nodes | Total BRAM18 estimate |
| --- | ---: | ---: | ---: | ---: |
| W4 internal / A8 | 7,521 | 6,729 | 98 | 14,348 |
| W6 internal / A8 | 7,521 | 12,453 | 98 | 20,072 |

The estimates are grouped by FINN operator name and sum to the original report totals. They are not synthesized or placed/routed resource numbers. A target's actual memory implementation, external weight bandwidth, folding and estimator limitations matter; merely changing the activation width does not prove the model will fit.

To investigate the accuracy/resource tradeoff, a resource-guarded run is queued on the same checkpoint, calibration images and 32 unlabeled evaluation images for W6/A7, W6/A6 and W4/A6, keeping first/last weights at W8 and other construction choices consistent. It will select the lower-activation candidate with the highest FP32 top-1 agreement on those same images (then smaller activation and weight widths as tie-breakers), attempt its full FINN conversion, and, if that succeeds, produce the same default-folding analytical estimates. This is exploratory selection on the evaluation examples, not a held-out accuracy evaluation; 32-sample FP32 agreement is not task accuracy. There are no results yet.

Artifacts, scripts, status and timings: benchmark PC `resnet50_comparison/finn/mixedpc_bram_breakdown_20261211/`, `quant_mixed_activation_sweep_20261211/`, `quant_activation_best_finn_20261211/`, and each named candidate directory. No FPGA timing, physical fit, energy or agent development-time measurement is claimed. No PR.
