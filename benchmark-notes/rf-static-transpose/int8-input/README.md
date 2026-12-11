# RF hls4ml input-width experiment

During HLS synthesis of the experimental full RF hls4ml graph, Vitis HLS warned that complete reshape of the 256-element `ap_int<32>` input would make an 8,192-bit port, exceeding its 8,191-bit limit and potentially shrinking the interface or breaking cosimulation. The reference QONNX model's input datatype is signed INT8; its legal domain is [-128,127].

A separate compiler-generated project sets the hls4ml input layer's result precision explicitly to `int<8>`, while retaining static transpose generation and the same quantized graph/weights. Its generated input typedef is `ap_int<8>`; with the same complete reshape the nominal input width is 2,048 bits. This is a change of input representation within the INT8 model domain, not proof of equivalence for arbitrary 32-bit values. Downstream precision inference and implementation resources can also change.

Host HLS C simulation produced 2,420/2,420 matching integer outputs for 220 RF signals and 352/352 for 32 synthetic inputs including -128 and 127. The latter reference had separately been checked against QONNX. Generation took 0.683 s, the 220-input C-simulation command 51.756 s and the synthetic C-simulation command 22.463 s, all on a loaded workstation; these are not agent development time or FPGA latency.

A guarded full-model HLS synthesis is queued after earlier compiler-generated synthesis and cosimulation jobs. **It has not yet run**, so disappearance of the warning, IP port correctness, timing, resources, C/RTL cosimulation and board behavior remain unverified. The 2,048-bit `io_parallel` port would still require an appropriate system interface; this is not an AXI integration.
