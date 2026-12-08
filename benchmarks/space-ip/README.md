# Space and aerospace FPGA IP inventory and experimental coverage

Research snapshot: 2026-12-08. Commercial products are examples, not IP cores that were purchased, licensed, or run here. This is a representative inventory, not an exhaustive catalog. Product marketing throughput is not compared with our prototypes.

| Area | Real vendor example | Candidate benchmark | Current experimental status |
|---|---|---|---|
| Telemetry channel coding | [bellcomtec CCSDS transmitter and RS encoder](https://www.bellcomtec.de/ip-cores) | Rate-1/2, K=7 convolutional encoding step | Own unframed one-bit state-transition primitive simulated and synthesized on xc7z020; not the commercial IP or a full CCSDS transmitter |
| Telemetry and FEC | [IPrium PCM/FM, LDPC, Viterbi, Reed–Solomon](https://www.iprium.com/) | CRC16 frame checking; later full encoder / decoder | Own CRC-16/CCITT-FALSE byte-update primitive simulated and synthesized on xc7z020; not a full telemetry protocol or their IP |
| Satellite modem | [IngeniArs CCSDS 131.2-B telemetry transmitter](https://www.ingeniars.com/wp-content/uploads/2021/01/ING-PUB-CCSDS_TM_IP_core-en-v1.26.pdf) | Modulation, FEC, baseband filtering | Basic FIR window evaluated earlier; full modem not implemented |
| Space imaging compression | [Hi-SIDE hyperspectral compression engine](https://hi-side.space/hi-side/) | CCSDS 123.0-B-2 image compression | Not implemented; no claim of standard compliance |
| Space network | [ESA SpaceFibre IP](https://www.esa.int/ro/articles/spacefibre) | SpaceFibre packet transport | Not implemented; PHY and link protocol have not been simulated |
| Image feature extraction | [Microchip Sobel IP](https://www.microchip.com/en-us/products/fpgas-and-plds/ip-core-tools/edge-detection) | 3x3 Sobel magnitude window | Own scalar-window HLS / RTL implementations evaluated; not full image-stream IP |
| DSP filtering | [AMD FIR filters](https://docs.amd.com/r/en-US/conversion-methodology/FIR-Filters) | 8-tap FIR dot-product window | Own HLS / RTL evaluated; not complete vendor FIR compiler IP |
| Space AI inference | [Space applications evaluating Vitis AI and Vitis HLS](https://arxiv.org/abs/2603.14091) | Complete ResNet / CNN | Small RF ResNet paths partially evaluated; matching all tools and complete end-to-end system pending |

## Tool and measurement distinctions

Direct HLS experiments explicitly used **Vitis HLS 2024.2**. hls4ml also emits C++ that is synthesized using Vitis HLS; the distinction is how HLS code is produced, not a different backend. FINN generally targets quantized neural networks and is not a normal compiler input for arbitrary FEC or CRC algorithms. Vitis AI compiles neural networks to instructions for a preexisting DPU rather than generating unique RTL per model. [AMD PG338](https://docs.amd.com/r/en-US/pg338-dpu/IP-Facts) specifies that DPUCZDX8G does not provide an RTL simulation model or support hw_emu. NNDCT CPU fake quantization can test numerical behavior but is not DPU hardware latency.

Current Vitis AI RF attempt: ZCU104 B4096 DPU target compilation succeeded, partitioned into three DPU and three CPU subgraphs; quantization produced 117/220 top-1 agreement with the float reference. This quantization did not meet an accuracy-preservation objective. FPGA/DPU end-to-end inference latency is not measured. The existing RF HLS / hls4ml results were for xc7z020 and therefore are not same-device comparisons with that DPU result.

ZCU104 device `xczu7ev-ffvc1156-2-e` support is downloading into the Vitis/Vivado 2024.2 installation. Once installation is explicitly reported complete, a remote watcher attempts the same-device HLS/RTL runs and RF HLS/hls4ml runs, recording their logs under `/home/user/ai-toolchain-benchmark-20261208`. Results are pending until checked. Clock periods, quantization, hardware interfaces, transactions, PS software and placement/routing still need to be matched before declaring a performance comparison.
