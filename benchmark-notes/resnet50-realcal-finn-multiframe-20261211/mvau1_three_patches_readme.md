# ResNet-50 FINN MVAU RTL: three real input patches

The synthesized `MVAU_hls_1` streaming IP was simulated on a 4×4 intermediate feature-map patch from each of three inputs: bus.jpg at (0,0), zidane.jpg at (13,21), and a resized CloudSEN patch at (45,52). The modified FINN simulation backend staged the threshold initialization file.

All **3,072/3,072 output values** matched the corresponding generic Python graph results exactly. Each 4×4 patch required **65,544 XSim cycles**, versus an analytical 65,536 cycles. Runtime per patch was measured on the shared CPU; it is not FPGA latency. Weights were fed directly as a stream; this does not test the separate weight streamer, AXI, the complete 56×56 layer or the model as a whole. The FINN model here uses the earlier one-image calibration, and these three inputs do not establish model accuracy. See `mvau1_three_patches_rtlsim.json` for hashes and timings.

The full-layer simulation remains queued behind a memory guard. A waiting process was replaced before executing so its generated `input_*.npy` and `output_0.npy` use a separate scratch directory from concurrent node tests; the old waiting state is preserved in `mvau1_full_layer_superseded_wait.json`. A separate one-pixel isolated-I/O XSim smoke test then passed 64/64 with 4,104 cycles; see `mvau1_isolated_io_smoke.py` and `.json`. This does not establish full-layer success.
