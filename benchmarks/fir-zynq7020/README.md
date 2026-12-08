# Eight-tap FIR window on Zynq-7020

This is one FIR dot-product primitive, not a complete continuously sampled filter with delay line, AXI, or a complete application. AI-assisted prototype; no upstream PR submitted.

Both designs use eight signed 16-bit inputs, signed 32-bit output and fixed coefficients `[3,-5,9,16,16,9,-5,3]`. Independent testbenches use the same seed and 1000 pseudo-random windows; the manual RTL XSim and HLS C/RTL XSim co-simulation both pass. Vivado/Vitis HLS 2024.2 target `xc7z020clg400-1` with 10 ns clock; reported resources are out-of-context post-synthesis, not placement or routing.

| Method | LUT | FF | DSP | BRAM tile | Simulated latency / interval |
|---|---:|---:|---:|---:|---|
| HLS | 151 | 61 | 0 | 0 | 1 cycle / 2 cycles |
| RTL | 275 | 33 | 0 | 0 | 1 cycle / 1 cycle |

The control interfaces differ: HLS uses ap_ctrl_hs, manual RTL start/done. Thus resource and initiation interval results include interface choices; they do not isolate the language's intrinsic efficiency. With no input/output timing constraints and no place and route, 100 MHz operation is not established. HLS command including C sim, synthesis, and co-simulation took 31.11 s; Vivado synthesis of manual RTL took 22.60 s and generated RTL 22.11 s. Concurrent runs, tool time only: code-writing time was not recorded. Fixed random vectors do not exhaustively prove correctness.

Reproduce with `vitis_hls -f run.tcl`, `vivado -mode batch -source hls_synth.tcl`, `vivado -mode batch -source synth.tcl`, and manual RTL simulation `xvlog --sv tb.sv fir_rtl.sv; xelab tb -s tb_sim; xsim tb_sim -runall`. The device/tool installation and licenses are required. FINN and hls4ml are neural network compilers and this standalone DSP task was not run through them. AMD lists FIR as a standard [FPGA DSP filter workload](https://docs.amd.com/r/en-US/conversion-methodology/FIR-Filters).
