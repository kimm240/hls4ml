## SmallCloudNet same eight real inputs: two partial precision settings

Both complete-model host C-simulation batches have finished using the same
eight exploratory CloudSEN12+ ROIs, FP32 model reference and labels.

| Generated typedef setting | CPU pixel-class agreement | Approximate label agreement | Mean/max abs logit error |
| --- | ---: | ---: | ---: |
| fixed<16,6> | 91.040% | 76.831% | 0.184947 / 1.558118 |
| partial fixed<24,6> | 99.927% | 79.468% | 0.001136 / 0.015342 |

Per-image CPU agreement for fixed<24,6>: 100%, 100%, 100%, 100%, 99.805%,
99.902%, 99.805%, 99.902%. Only 69 selected typedefs were widened; remaining
intermediate types were not regenerated. This is evidence for a precision
sensitivity on eight ROIs, not dataset accuracy, RTL equivalence or FPGA
latency. The ROI preprocessing is approximate and training overlap unknown.
The 1,729.08 s and 2,302.14 s host C-sim wall times were taken under different
concurrent loads; they are not FPGA runtimes or independent development times.
Details: models/smallcloudnet_beavercube/real8_precision_comparison_20261210.json
and compare_real8_precisions.py.
