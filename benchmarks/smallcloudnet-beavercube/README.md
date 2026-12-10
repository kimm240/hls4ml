# SmallCloudNet exploratory C-simulation benchmark

This experiment follows a pretrained SmallCloudNet checkpoint and 32x32
CloudSEN12+ patches through ONNX preprocessing and hls4ml with an experimental
ONNX InstanceNormalization extension. It is a work in progress, not an
end-to-end FPGA benchmark. `source_manifest.json` and
`cloudsen_real_batch_manifest.json` identify the model source and samples.
Approximate preprocessing is used; training-data overlap and original training
preprocessing have not been verified.

The scripts in this directory record the experiments as run and contain
absolute paths from the original remote workstation. They require the hls4ml
project, its generated firmware, local model and image fixtures, Vitis HLS
2024.2 and Python environments; generated projects, weights and datasets are
not committed here. The experimental extension is on the separate branch
`bench/onnx-instancenorm-extension`. These files are evidence, not a portable
one-command reproduction, and are not part of the hls4ml package API.

One synthetic input: 1024/1024 output class pixels agree with CPU FP32;
max/mean absolute logit differences are 0.28350/0.05468. Initial real-input
comparison is running. On the third real input, manual replacement of 69
`fixed<16,6>` typedefs with `fixed<24,12>` raised CPU pixel agreement from
84.08% to 98.63%; remaining types were not recalculated. This intervenes on
input, intermediate and some parameter types together and does not identify
the offending layer. The partial four-way precision diagnostic is recorded in `precision_factorial.md`. One sample
and exploratory preprocessing do not establish task accuracy.

All stated comparisons are host C simulation, not FPGA latency or RTL
correctness. The full model has not yet completed synthesis or timing closure;
the Vitis AI DPU result is a partitioned compilation, not DPU inference.
The timestamped scripts and JSON are diagnostic evidence. Do not infer an
independent agent development duration from their execution times.
