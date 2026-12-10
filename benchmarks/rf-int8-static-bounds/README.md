
## RF INT8 static-bound direct HLS: RTL result

The static-bound model-specific direct-HLS variant passed Verilog co-simulation
on five held-out RF signals: all 55 integer outputs equal QONNX. Its HLS
estimate is 20,976 cycles and RTL report gives 20,993–21,018 cycles, average
20,998; observed minimum exceeds the estimate by 17 cycles (0.081%). Five
transactions, AXI memory model, 10 ns target, no CPU transfers or board run.
The original dynamic-bound direct-HLS design used the same graph/weights and
inputs, passed the same five output checks and took 252,353–252,378 cycles;
its HLS top-level latency was unknown. Static specialization changed the
generated hardware and HLS resource estimates (LUT 15,980 vs 6,081, DSP 70
vs 4); this is not simply an improved estimate for identical RTL. Static
variant OOC route completed; see routed_comparison.md for resources and timing limits.

For the original dynamic-bound direct-HLS design, OOC route completed:
2,858 LUT, 3,922 FF, 4 DSP, 16.5 BRAM tiles, WNS +4.410 ns at 10 ns,
implementation invocation 362.11 s on shared host. The existing FINN
OOC route for the same QONNX graph used 17,839 LUT, 5,752 FF, 1 DSP,
5 BRAM tiles, 1 URAM; WNS +4.499 ns. Direct HLS has AXI memory interfaces;
FINN is a streaming architecture. Neither includes the full CPU/FPGA system;
OOC clocks and ports are not board timing signoff. Inputs for the FINN cycle
measurement differ from the five direct-HLS transactions.

The static experiment marker is written after the source transformation,
01:43:37Z; RTL completion 01:45:36Z is 119 s after that marker and excludes
the initial editing/earlier task and model preparation. It is not a clean
independent-agent development time. C synthesis/packaging and co-sim commands
ran on a shared host. Raw results under rf/direct_integer8_static_bounds_20261210
and rf/direct_integer8_finn_matched_20261210.
