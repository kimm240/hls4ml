# Sobel window comparison on Zynq-7020

Status: **one primitive only**. This is not a camera, YOLO model, full FPGA/PS design, AXI measurement, or end-to-end system benchmark. No upstream PR was opened. Generated with assistance from OpenAI Codex; review before reuse.

## Identical numerical work and target

Eight unsigned 8-bit pixels from a 3x3 window, Sobel Gx and Gy using signed integer arithmetic, and 11-bit output `abs(Gx)+abs(Gy)`. Pixel centre is unused. The same LCG seed and 1000 windows were used by the C/HLS and RTL testbenches; both passed. Vivado/Vitis HLS 2024.2, `xc7z020clg400-1`, 10 ns clock constraint. Results are out-of-context post-logic synthesis, not routed.

| Method | Validation | LUT | FF | DSP | BRAM tile | Simulation latency / interval |
|---|---|---:|---:|---:|---:|---|
| HLS | C sim + XSim co-sim pass (1000 windows) | 83 | 41 | 0 | 0 | 1 cycle / 2 cycles, HLS control handshake |
| RTL | XSim pass (1000 windows) | 93 | 12 | 0 | 0 | 1 registered cycle / 1 cycle, start/done |

The interfaces and control protocols differ, so the interval and logic counts reflect those design choices; this is not a controlled comparison of language efficiency. Inputs and outputs have no I/O timing constraints. The RTL timing report has WNS N/A, while the HLS WNS reflects constrained internal paths only; neither proves this IP meets 100 MHz in a system. No reset/AXI buffering, routing, power, memory transfer or full image pipeline is included. HLS command (C sim + synthesis + co-sim) was 31.02 s, Vivado RTL synthesis 22.65 s and HLS-generated RTL synthesis 22.02 s, concurrent on a Ryzen 7 5700G. These are tool wall times, not agent coding time. The start of the coding effort was not recorded.

## Reproduce

With Vitis HLS and Vivado 2024.2 in PATH, run `vitis_hls -f run.tcl`; then `vivado -mode batch -source hls_synth.tcl` and `vivado -mode batch -source synth.tcl`. For manual RTL simulation run `xvlog --sv tb.sv sobel_rtl.sv`, `xelab tb -s tb_sim`, and `xsim tb_sim -runall`. Tool licenses and device files are required. Fixed random vectors do not prove correctness exhaustively.

## Workload context and gaps

Commercial FPGA IP catalogs include [Sobel edge detection](https://www.microchip.com/en-us/products/fpgas-and-plds/ip-core-tools/edge-detection) and [FIR filters](https://docs.amd.com/r/en-US/conversion-methodology/FIR-Filters); AMD cites imagery, connectivity, signal processing and machine learning among [aerospace workloads](https://www.amd.com/en/solutions/aerospace-and-defense.html). Other useful candidates include FFT, demosaicing, image convolution, and low-bit CNN inference. FINN and hls4ml are neural-network compilers, so an arbitrary FIR or Sobel IP is not a normal native input; native support should not be inferred from this experiment. See [FINN FAQ](https://finn.readthedocs.io/en/latest/faq.html) and [hls4ml status](https://github.com/fastmachinelearning/hls4ml/blob/main/docs/intro/status.rst).

Previous RF ResNet experiments in the remote benchmark workspace use different interface protocols, precisions or target FPGA devices for some toolchains. They are not equivalent full-model comparisons. YOLO's full model was not run end-to-end across these tools. A fair future comparison requires identical model weights, tensor layouts, quantization, accuracy threshold, device, I/O and measurement boundaries; CPU/FPGA transfer and post-route timing should be separately reported.
