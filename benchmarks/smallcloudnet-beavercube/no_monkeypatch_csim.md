## No-monkeypatch integration full-model C-sim: one synthetic input

The project generated using the combined inputless fix and experimental
InstanceNormalization extension completed host C simulation for one
synthetic 32x32 image. All 4096 output logit values exactly matched the
previous C-simulation output as printed in the generated result logs, and
all 1024 pixel classes matched FP32. Maximum logit error versus FP32 was
0.283498. Equality here is of the recorded text values, not a bitwise
comparison of internal fixed-point values. The project used a previously
exhaustively index-checked compact replacement for 13 generated convolution
buffers; original generated buffer code was not run in this experiment.
One synthetic input does not establish general correctness, real-data
accuracy, RTL behavior, resource use, or FPGA timing. Result:
models/smallcloudnet_beavercube/hls4ml_deconv_no_monkeypatch_compact_20261210/
comparison.json and csim_no_monkeypatch.log. The independent eight-real-image
baseline and wider-precision run use earlier generated projects.
