# Four-point complex FFT, Zynq-7020

This small unscaled four-point forward transform has complex signed 16-bit inputs and signed 19-bit outputs. It is a benchmark primitive, not an FFT vendor IP implementation or a complete satellite receiver. A deterministic 256-vector test passes for Vitis HLS C/RTL XSim against a floating-point DFT reference, and manual RTL XSim against an integer DFT reference.

Both are synthesized with Vivado 2024.2 for xc7z020clg400-1: HLS 296 LUT / 0 FF, handwritten RTL 296 LUT / 145 FF; neither uses BRAM or DSP. HLS generated a **combinational** design with no clock, reporting zero cycle latency, whereas handwritten RTL registers outputs and is a one-cycle design. This is not a controlled area or latency comparison: register boundaries, input and output timing constraints, and handshakes differ. Zero simulation cycles are not zero physical delay. No routed timing, AXI, system measurement, energy or code-writing time was measured.

Run `vitis_hls -f run.tcl`, then `vivado -mode batch -source hls_synth.tcl` and `vivado -mode batch -source synth.tcl`; manual RTL uses `xvlog --sv tb.sv fft4_rtl.sv`, `xelab tb -s tb_sim`, `xsim tb_sim -runall`.
