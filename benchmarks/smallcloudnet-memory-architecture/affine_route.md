## SmallCloudNet channel-affine operator: OOC implementation completed

For one 64x1024 channel affine operator using the first model scale/bias,
Vitis HLS 2024.2 plus Vivado completed OOC routing for xczu7ev-ffvc1156-2-e,
10 ns target: 1,347 LUT, 2,215 FF, 1 DSP, 1.5 BRAM tiles, WNS +7.586 ns,
zero failing setup endpoints, implementation invocation 340.15 s wall on a
shared host. The report warns HD.CLK_SRC is unset in OOC mode, limiting clock
skew estimation; external system and port constraints are not signoff.
This is one operator with synthetic C/RTL test data, not whole-model routing
or board performance. One XSim transaction matched all 65,536 outputs and
took 73,812 cycles. Reports and logs: models/smallcloudnet_beavercube/
channel_affine_modelshape_hls_20261210/channel_affine/hls/impl/verilog/report/.
