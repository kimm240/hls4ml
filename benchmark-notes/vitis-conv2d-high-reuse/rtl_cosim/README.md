# RTL co-simulation: high reuse Conv2D kernel

Vitis HLS 2024.2, Zynq-7020 `xc7z020clg400-1`, 40 ns target, integer inputs/weights, 6 input terms, 8 output channels and reuse factor 12. The copied generated `nnet_utils/nnet_conv2d_resource.h` is identical to the patched template in this branch (blob `c57f4c90a5acb2e927662808af9eb4b1ea409ab3`).

- C simulation: 20 input samples, 160 scalar outputs matched, 12.021 s elapsed.
- HLS synthesis: successful, 34.218 s elapsed; estimate 1,079 LUT, 1,255 FF, 6 DSP, 0 BRAM18. HLS estimated latency 40 cycles; these are pre-implementation estimates.
- XSim C/RTL co-simulation: PASS, 20 samples and 160 outputs matched, 24.329 s elapsed. Tool report shows 38 cycles latency and 39 cycles interval for this test. The HLS estimate and co-simulation measurements have distinct reporting boundaries.
- This tests one small convolution, not the full RF model, board behavior, AXI transfer, or post-route timing. FPGA power was not measured. Agent development time is not recorded.

The scripts capture the original host environment. Copy a generated hls4ml Vitis `firmware/nnet_utils` directory into this directory and ensure it contains this branch's patched Conv2D resource template. `run.sh` additionally depends on the experiment host's timing helper and paths; adapt it to another machine. Original evidence: `timing/conv2d_reuse12_rtl_{csim,csynth,cosim}.{json,log}` on the remote host.
