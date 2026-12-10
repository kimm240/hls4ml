# Direct HLS EuroSAT first-convolution RTL co-simulation

On 2026-12-09, Verilog XSim co-simulation passed: all 802,816 int32 values
matched the reference for one real image and quantized per-channel weights.
The exact 7x7 convolution is covered, not the rest of ResNet-18 or accuracy.
The report shows 205,960,024 cycles for one transaction; no initiation
interval can be inferred. C synthesis estimated 118,013,972 cycles, which
is substantially lower; the reason has not been isolated. The AXI testbench
memory model is part of this simulated design, but this is not a board or
end-to-end CPU transfer measurement. XSim wall time was 10,460.75 seconds.

This and the ScaleHLS first-convolution test use the same input, weights,
reference and target part. They have materially different interfaces: direct
HLS has AXI masters, while ScaleHLS uses partitioned external memory ports.
Thus the cycle and resource figures are not a controlled equal-system
comparison. One sample does not establish general correctness or timing closure.
