# Direct HLS on the FINN RF integer graph

This is an agent-written, model-specific implementation, not a general ONNX
compiler. It reads the same integer graph, weights and thresholds used by the
FINN RF experiment. The source graph, model weights, RF fixtures, generated
`weights.h`, and vendor toolchain are not included; `generate.py` assumes
the original remote workspace paths and regenerates them there. This branch
alone is not a portable one-command reproduction.

The native implementation matched all 2,420 integer outputs of the QONNX
reference across 220 held-out RF signals. Vitis HLS C simulation independently
passed 5 of these signals. Full-model Verilog C/RTL co-simulation passed five inputs (all 55 outputs)
with latency 252,353–252,378 cycles for an AXI simulation memory model.
The direct code stores integer activations in 16-bit variables even though
their values are 8-bit; its AXI memory interface differs from FINN streaming.
The exact model-specific quantization differs from the FP32 source model and
the separately quantized Vitis AI model.

Vitis HLS 2024.2 synthesis on xczu7ev-ffvc1156-2-e at a 10 ns target gave
6,081 LUT, 4,160 FF, 4 DSP, 37 BRAM18 estimates and unknown top-level cycle
latency. These are not post-route results or complete system resources.
The measured 73 s from this coding intervention to a five-sample native PASS
used prior model, data, toolchain and extensive project context; it is not an
independent fresh-agent development time or final verification duration.
The detailed text, validation result, HLS report and scripts are included.
