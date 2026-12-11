# 2,048-bit INT8 reshape identity probe

A second isolated Vitis HLS 2024.2 microkernel copies 256 signed INT8 inputs to 256 outputs using complete array reshape and `ap_vld`. Two vectors containing all values from -128 to 127 in forward and reverse order were checked element by element. C simulation and Verilog C/RTL cosimulation passed: **512/512 output elements matched**. The generated input is `input [2047:0] x`; the warning HLS 214-292 did not appear. XSim reports 257 cycles latency per transaction and interval 258 for this microkernel at the 40 ns constraint, not for the RF model.

The combined C simulation, HLS synthesis and cosimulation command took 44.486 s on a loaded workstation. It is not FPGA latency or agent development time. This checks the isolated identity interface, not the full RF graph, AXI integration, timing closure or board execution. The full INT8 RF HLS synthesis is separately queued.
