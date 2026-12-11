# SmallCloudNet: same eight exploratory labeled patches

Recomputed from the same eight CloudSEN12-derived 32x32 patches and saved
outputs. Four semantic classes have nonzero union. These are CPU execution
or host C simulation results; no row is FPGA inference.

| Path | Correct pixels / 8192 | Pixel accuracy | Mean IoU | Pixel agreement with FP32 |
|---|---:|---:|---:|---:|
| FP32 CPU | 6512 | 79.49% | 41.03% | 100% |
| hls4ml fixed<16,6> host C sim | 6294 | 76.83% | 39.12% | 91.04% |
| hls4ml partially widened fixed<24,6> host C sim | 6510 | 79.47% | 40.93% | 99.93% |
| FINN fake-quant graph on CPU | 6540 | 79.83% | 40.93% | 97.52% |

FINN is a fake-quant CPU graph calibrated using synthetic data, not FINN
RTL or FPGA execution. The widened HLS case changes selected typedefs
manually; it is not a uniformly 24-bit model and has no hardware result.
Approximate preprocessing, unknown training overlap and only eight patches
make these exploratory rather than dataset-level accuracy. The first class
accounts for 6,407 of 8,192 pixels; pixel accuracy alone can be misleading.
Data and saved outputs remain local; the
[comparison script](compare_real8_labeled_allprecisions.py) requires them.
