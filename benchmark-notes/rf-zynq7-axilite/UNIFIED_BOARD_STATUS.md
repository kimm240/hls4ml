# Direct HLS on the same Zynq RF workload

The full quantized RF model and weights from this branch were tested with Vivado/Vitis HLS 2024.2 for xc7z020clg400-1, target 40 ns. C simulation matched 55 reference logits for 5 inputs in a 15.076 s timed stage, HLS synthesis took 42.214 s, and C/RTL XSim co-simulation passed in 39.185 s. HLS's co-simulation report gives 21,425–21,563 cycles for those samples; this is a simulator result, not a measured FPGA cycle count. Stage wall times include wrapper polling and exclude prior development.

The generated AXI-Lite map packs four int8 inputs per 32-bit word starting at 0x100; 11 outputs start at 0x040, with ap_start and ap_done at control bits 0 and 1. The prior direct RTL instead writes 256 individual 32-bit registers. The ARM runner and block design use the generated HLS map. The first ARM build failed due to an incorrect start.S path and the retry built cleanly; both logs are retained on the remote host.

The 25 MHz processing-system/AXI/HLS-IP block design validated with base address 0x40000000. Whole-system synthesis and implementation started 2026-12-10 06:47:07 UTC; hardware verification is waiting for completion and positive timing. An OOC HLS implementation is also running. No HLS hardware execution, routed whole-system resource result or measured CPU-to-FPGA latency is claimed yet. Existing work is an inherited agent implementation, not a fresh-agent development-time measurement.

Subsequently, OOC and full-system implementation completed and the actual board matched 2,420/2,420 integer reference outputs on 220 inputs. See board/README.md and its linked evidence for the same-board CPU/FPGA timings, resource usage and limitations.
