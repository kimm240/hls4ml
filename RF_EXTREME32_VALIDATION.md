# Same RF model: extreme-value functional check

Same model-specific integer QONNX graph, weights and 32 synthetic inputs are used across these rows. Inputs include all -128, all 127, alternating signed extremes, a ramp and seeded random values. QONNX produces the reference values. This is an edge-value correctness check, not a representative RF accuracy measurement.

| Implementation | Validation stage | Values matching QONNX |
|---|---|---:|
| hls4ml + experimental MultiThreshold | native Vitis HLS C simulation | 352 / 352 |
| Direct HLS, dynamic loop bounds | native C++ execution | 352 / 352 |
| Direct HLS, static loop bounds | native C++ execution | 352 / 352 |
| Direct RTL | XSim Verilog simulation | 352 / 352 |

Direct RTL took 198,656 compute cycles for each of the 32 cases; the testbench excludes input writes and output reads from this number. Its XSim invocation took 8.83 seconds on the shared host, which is not FPGA runtime. The HLS rows here do not represent RTL co-simulation; separate five-input RTL co-sim results are in the comparison record. No board/CPU transfer time or post-route system timing is represented.

Local inputs and independent QONNX reference: `rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/{inputs.txt,qonnx_reference.txt}`. Full XSim logs, modified testbench, weight files and result JSON: `rf/direct_rtl_integer8_synthetic_edge32_20261210/`. The runner requires the existing RF fixtures and generated artifacts at the local workspace paths stated in its source. Synthesis, development time and model accuracy are not measured by this check.
