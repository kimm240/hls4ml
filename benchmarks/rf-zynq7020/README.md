# RF ResNet full-model experiment — Zynq-7020

Experimental partial comparison, not a finished multi-tool benchmark. Both paths target `xc7z020clg400-1`, Vivado/Vitis HLS 2024.2, target clock 16 ns. The complete neural network is a small 1D ResNet, two residual blocks, eight channels, 11 output classes, model input `[1,2,128]` and floating-point model SHA-256 `adb89c26467e1909d609dd0385c51b2634572a16574f1f23d69e0c7079ac924c`. It is a locally trained prototype using RadioML2016.10a; 29.77% test accuracy on 220 stratified signals. This is not a high-accuracy deployed classifier. Model files and data are in the remote experiment workspace but are not included here.

Both implementations use the same learned model and 32-bit fixed-point configuration; graph layout, architecture, rounding details and interfaces differ. C-level inference on 220 held-out signals agreed with the FP32 reference's top-1 output in 219/220 cases for each implementation. This does not establish exact bitwise equality between the two implementations or verify the full data distribution. hls4ml required local source changes and a model-specific channels-last rewrite.

| Method | C/RTL co-simulation | LUT | FF | DSP | BRAM_18K equivalent | WNS after OOC synthesis |
|---|---|---:|---:|---:|---:|---:|
| Direct HLS | one transaction, 164470 cycles | 3898 | 5828 | 8 | 9 | +2.429 ns |
| hls4ml | two overlapping transactions, 27309–53050 cycles | 19680 | 32388 | 12 | 32 | +6.454 ns |

At the assumed 16 ns clock these co-simulation observations correspond to 2.63152 ms and 0.43694–0.8488 ms respectively, but do not form a controlled end-to-end speed comparison. Direct HLS uses AXI memory and its simulated memory model, while hls4ml uses streams with internal weights. The testbenches and transaction counts differ, hls4ml transactions overlap, and neither measures CPU preprocessing, transfer, driver, postprocessing, power, or real board execution. Constraint coverage differs and OOC synthesis does not model final clock placement; WNS is not post-route timing proof. Same model and FPGA target alone do not make these systems equivalent.

The direct HLS command including C sim, synthesis, and C/RTL co-sim took 45.19 s. The hls4ml flow had separate generation, FIFO profiling, C simulation, synthesis and co-simulation phases and cannot fairly be compared with that combined time. The initial developer/agent code-writing start was not recorded, so full development time cannot be reconstructed. Out-of-context synthesis is not place and route.

FINN full-model attempts using FP32 and a 4-bit QONNX variant failed dataflow conversion; only one layer was synthesized previously. Vitis AI compiled a partitioned model for a ZCU104 DPU, which is a different device; neither result is an equivalent full-model latency comparison. See [the FINN experimental Conv1D rewrite](https://github.com/kimm240/finn/blob/feat/conv1d-lowering/CONV1D_EXPERIMENT.md) for limitations. No upstream PR was submitted.

Raw reports are in `reports/`. Direct HLS source and Tcl are retained, but `data.h`, `tb.cpp`, model weights and dataset are not included here; this branch alone does not reproduce the model experiment. The full working copy is `/home/user/ai-toolchain-benchmark-20261208` on the experiment PC. AI-assisted work; review before reuse.
