
## RF ResNet: direct HLS on the same FINN integer graph

Agent-written model-specific direct HLS implementation reads the same FINN
8-bit QONNX graph initializers and quantized inputs, thresholds and weights.
It implements the complete small RF ResNet, including both residual blocks,
threshold quantization and the final merged mean/FC transform. The same
INT8 values are held in 16-bit intermediate C++ storage; the implementation
uses AXI memory interfaces rather than FINN's streaming architecture.

Native C++ and QONNX matched all 11 integer outputs for all 220 held-out RF
signals (2,420/2,420 values). Vitis HLS C simulation separately matched all
55 outputs for 5 of those signals. C synthesis completed for
xczu7ev-ffvc1156-2-e, 10 ns target, 2024.2: 6,081 LUT, 4,160 FF, 4 DSP,
37 BRAM18 estimated; the top latency is unknown in the report. This is an
HLS estimate, not post-route resource use or a full CPU/AXI system.
Verilog C/RTL co-simulation is running; no RTL correctness or latency is
claimed until it finishes. The Vitis compile-and-package invocation wall time
was 49.24 s on the shared host.

Code-generation/development marker 2026-12-10T01:33:47Z and native 5-sample
PASS marker 01:35:00Z give 73 s elapsed for this particular implementation
and native check. This is NOT an independent fresh-agent task: the agent had
extensive prior context, a prepared quantized graph, model weights, toolchain,
reference data, and a working environment; it excludes the earlier work needed
to create and validate them. It also predates 220-sample, synthesis and RTL
results, so is not specification-to-final-verification time. Logs, scripts and
markers: rf/direct_integer8_finn_matched_20261210/.
