# EuroSAT pooling rewrite: 200-image CPU QONNX comparison

On the same 200 class-balanced held-out images, the input graph and graph with
pooling rewrite each classify 190 correctly and agree on all 200 top-1
predictions. Maximum absolute logit difference is 3.814697265625e-6; mean is
3.513870865390345e-7. Elapsed wall time was 1077.85 seconds on a concurrently
loaded machine. This evaluates the pool rewrite on CPU QONNX; it does not
validate RTL, hardware, end-to-end offload, or execution time on FPGA.

The script expects to be placed in models/eurosat_resnet18 beside
test_subset.npz and finn_perchannel/. The model and dataset are not bundled;
see parent benchmark for preparation. The JSON and NPZ contain the recorded
summary and raw per-sample output data.
