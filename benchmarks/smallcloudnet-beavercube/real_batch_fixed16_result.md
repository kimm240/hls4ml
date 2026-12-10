## SmallCloudNet fixed<16,6>: eight exploratory real patches complete

One C-sim run over eight 32x32 CloudSEN12+ patches completed in 1,729.08 s
on the shared CPU; this is not FPGA latency. CPU FP32 vs HLS per-pixel
prediction agreement was 91.04% overall (8,192 pixels); per image it was
100%, 100%, 84.08%, 100%, 86.62%, 91.99%, 74.61%, and 91.02%. The
approximate majority-downsampled labels matched CPU FP32 on 79.49% and HLS
on 76.83% of these pixels. These are eight exploratory ROIs, with uncertain
training overlap and approximate preprocessing, not benchmark dataset accuracy.
No RTL/FPGA execution is implied. Result details and scripts are in
models/smallcloudnet_beavercube/hls4ml_real_batch_csim_20261210/result.json,
labeled_comparison.json, and compare_real_batch_labels.py. The matching
fixed<24,6> run on the same eight patches is still in progress.
