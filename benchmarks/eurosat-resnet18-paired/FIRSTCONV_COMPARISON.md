# EuroSAT ResNet-18 first convolution: current comparison

This table covers one convolution only, not whole-model inference. Direct HLS,
direct RTL and ScaleHLS use the same int8 input/weight and int32 accumulation
fixture from the per-channel quantized checkpoint. Per-channel scaling, bias,
activation, the rest of the network and CPU/FPGA transfers are outside the
comparison. The three designs have materially different interfaces.

| Route | Functional evidence | Cycles | Resource evidence | Interface / limitation |
| --- | --- | --- | --- | --- |
| Direct HLS | C simulation: 802,816 exact outputs for one real sample; native C++ also tested synthetic cases. XSim running. | HLS estimate 118,013,972 | HLS estimate LUT 4,230, FF 3,287, DSP 1, BRAM18 6 | AXI masters/control; excludes system memory and actual transfer delays |
| Direct RTL | Verilator: all 802,816 exact outputs for real, random, and extreme cases; deterministic backpressure tested | 118,816,768 in always-ready Verilator simulation | OOC post-route LUT 234, FF 95, DSP 2, BRAM 0; WNS +6.965 ns at 10 ns | idealized external combinational read ports and ready/valid output; no AXI or external memory timing |
| ScaleHLS + Vitis HLS | Generated native C++: all 802,816 exact outputs for real, random, and extreme cases; XSim running | HLS estimate 59,006,992 | HLS estimate LUT 15,296, FF 6,273, DSP 83, internal BRAM 0 | 36 partitioned ap_memory banks (21 input, 7 weight, 8 output); external memory/interconnect excluded |
| hls4ml | Whole model C simulation completed but 0/3 top-1 agreed with FP32 CPU; standalone first-convolution diagnostic compiling | no valid value | no valid value | fixed-point model and different I/O; cause of mismatch unproven |
| FINN | Whole-model graph-rewrite CPU evaluation: 190/200 correct, 200/200 top-1 agreement before/after pooling rewrite; lower-PE HLS IP generation running | no validated first-layer cycle figure | no comparable first-layer value | full-model streaming partition; not board or RTL inference evidence |
| Vitis AI DPU | No comparable validated EuroSAT first-layer result | unavailable | unavailable | no DPU timing simulation or inference claim |

Direct HLS synthesis reports are estimates; RTL resources are a routed
out-of-context result; do not rank resource efficiency across rows. The
ScaleHLS external banks require a nontrivial system and its HLS estimate
does not model those memories. Clock-to-cycle conversion at 100 MHz is
hypothetical until clocks and interface timing are verified.

Timing scope: ScaleHLS DSE and code generation took 781.84 s and subsequent
HLS compilation and packaging 110.41 s on the loaded host. Direct HLS had
18 s csynth measured inside its Tcl script and a 49.15 s invocation that
also included C simulation; the timings are different scopes and are not
independent-agent development times. Direct RTL OOC route took 376.69 s on
the shared host. The measured direct HLS 112 s spec-to-native-test interval
was not an independent-agent trial. See individual reports and logs before
drawing comparisons.
