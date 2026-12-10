
## ScaleHLS EuroSAT first-convolution RTL co-simulation completed

The previous statement that co-simulation was still running is superseded.
The run completed on 2026-12-09 19:15 KST before the PC reboot:
Verilog XSim C/RTL co-simulation PASS with all 802,816 signed 32-bit output
values matching the precomputed reference for one real EuroSAT input and its
quantized weights. The full 7x7 first convolution is tested, not ResNet-18.
The report gives 59,007,004 cycles for one transaction; initiation interval
is unavailable from a one-transaction test. At the requested 10 ns clock this
corresponds to 590.07004 ms if the clock is met, not a measured board time.
The simulated IP uses partitioned external memories, not a full AXI system.
No place-and-route timing, device fit, end-to-end transfers, dataset accuracy,
or complete-model inference is established by this result.

Earlier HLS C synthesis estimated 59,006,992 cycles and 15,296 LUT, 6,273 FF,
83 DSP, and zero internal BRAM. HLS estimates are not post-route utilization.
XSim co-simulation wall time was 8,611.28 seconds on a shared host, not FPGA
latency. Evidence: models/eurosat_resnet18/direct_firstconv/scalehls/
memory_full_cosim.log and euro_firstconv/hls/sim/report/euro_firstconv_cosim.rpt;
testbench: memory_full_cosim_tb.cpp; input/weight/reference fixtures are local.
