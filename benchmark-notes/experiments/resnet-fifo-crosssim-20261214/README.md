# FINN FIFO stream cross-simulator check

A representative FIFO uses FINN's unmodified `finn-rtllib/fifo/hdl/fifo.sv` at commit `893210c3918371cde59fdb58731393e77e5b6042` (file SHA-256 `88ad786a5885c7994c7e2d26e1ef2ffdf688310e941feaa0651332da49ec58c4`). The wrapper configures width 32, depth 2. This is a standalone FIFO experiment, not a claim that the entire model or every FIFO configuration was tested.

The input is the actual FINN-packed, one-image ResNet-50 input stream: 150,528 32-bit words, file SHA-256 `7d4a3073115293fd49f873452d799dfcd18b9bd6a958aaeee8005060ad1164a1`. Preparation and the Verilator driver are documented in the neighboring `resnet50-verilator-stream-20261214` experiment.

- Verilator 5.055 devel: the driver sent and received all 150,528 words in order; the output file was byte-for-byte equal to the input. Output ready was held high; 150,530 driver cycles and 0.04 s process wall time were reported.
- Vivado XSim 2024.2: `fifo_xsim_tb.sv` inserted periodic input and output stalls and checked all 150,528 words in order, passing after 175,619 cycles; process wall time was 3.84 s.

The two stimuli have different stalls and testbench overheads; their cycles and wall times are not comparable as a benchmark. The FIFO is only transport logic: this does not validate ResNet numerical operations, its full design, hardware timing, or resource usage. One input does not prove general correctness.

To reproduce, obtain that FINN revision and the input using the neighboring preparation script. `fifo_xsim_tb.sv` references the original experiment's absolute input path; adapt that path for another workspace. Build the wrapper and FIFO with the neighboring `driver.cpp` for Verilator. For XSim compile `fifo.sv fifo_top.sv fifo_xsim_tb.sv` with `xvlog --sv`, elaborate using `xelab --timescale 1ns/1ps tb -s fifo_probe`, then run `xsim fifo_probe --runall`. Inspect `TEST_PASS` and verify the word count. The first local XSim elaboration attempt lacked the timescale option and failed; the separate retry passed.

## Matching no-stall control

An additional XSim test used continuous input valid and output ready, matching the Verilator driver's no-stall policy. It passed the same 150,528 input words in **150,530 cycles**, the same cycle count as the Verilator test. The XSim process took 3.75 s; Verilator took 0.04 s, but those host wall times include different testbench and simulator startup costs and are not FPGA performance. The testbench is `fifo_xsim_nostall_tb.sv`; it also references the experiment machine's absolute input path. This is one FIFO configuration, not whole-network equivalence.
