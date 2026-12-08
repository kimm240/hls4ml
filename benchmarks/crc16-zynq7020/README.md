# CRC-16 byte-update primitive, Zynq-7020

Byte-at-a-time CRC-16/CCITT-FALSE update, polynomial 0x1021, init 0xffff, no reflection and no final XOR. XSim of manual RTL and HLS C/RTL co-simulation pass the standard `123456789` -> 0x29b1 check vector. This checks one nine-byte message; it is not exhaustive, is not a complete telemetry protocol, and no commercial IP is used.

Device xc7z020clg400-1, Vitis HLS and Vivado 2024.2, 10ns target, out-of-context synthesized: HLS 17 LUT, 20 FF, manual RTL 12 LUT, 17 FF; neither uses DSP or BRAM. HLS co-sim latency 7 cycles and interval 8; manual RTL is one registered cycle and accepts a new state/byte per cycle. These designs have different control interfaces and scheduling. No I/O timing, place and route, AXI, PS transfer, system throughput, or recorded coding time. CRC check vector alone is not an exhaustive correctness test.

Reproduce with `vitis_hls -f run.tcl`, `vivado -mode batch -source hls_synth.tcl`, and `vivado -mode batch -source synth.tcl`; manual RTL test: `xvlog --sv tb.sv crc16_rtl.sv`, `xelab tb -s tb_sim`, `xsim tb_sim -runall`.
