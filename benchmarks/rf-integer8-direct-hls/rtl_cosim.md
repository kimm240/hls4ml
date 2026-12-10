
## Direct HLS / FINN: same 8-bit RF graph, RTL check completed

Direct HLS C/RTL XSim completed PASS for five held-out RF inputs, with every
one of 55 integer outputs equal to the QONNX reference. Per-transaction
latency in the report was 252,353–252,378 cycles, mean 252,358, at a 10 ns
target; this is an RTL simulation with an AXI memory model, not an on-board
or complete CPU/FPGA measurement. The HLS synthesis report did not determine
the top-level cycle latency. Its estimated resources were LUT 6,081,
FF 4,160, DSP 4, BRAM18 37; post-route implementation is running.

The existing FINN implementation of this same quantized graph had 3-sample
bit-exact RTL checks, a separately measured 36,131-cycle single frame, and
OOC post-route LUT 17,839, FF 5,752, DSP 1, BRAM tiles 5, URAM 1. Those
figures use a streaming architecture versus the new AXI-based serial HLS
design; they omit host quantization/transfers, use different verification
transactions and report resources at different stages. They must not be
presented as an equal-boundary resource or end-to-end performance ranking.

From this intervention's recorded development start 01:33:47Z to RTL cosim
completion 01:37:36Z was 229 seconds wall time. This includes build and
simulation, but is not an independent fresh-agent experiment: the trained
model, quantized graph, fixtures, tooling and extensive context already
existed. It does not include previous model-development/quantization work or
post-route implementation. The standalone cosim invocation took 62.15 s wall
and synthesis/package invocation 49.24 s on the shared host. Evidence:
rf/direct_integer8_finn_matched_20261210/cosim.log and
rf_integer8/hls/sim/report/rf_integer8_cosim.rpt.
