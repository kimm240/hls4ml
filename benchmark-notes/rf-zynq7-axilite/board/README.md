# Direct HLS RF model: physical Zynq board validation

The direct Vitis HLS RF IP ran on the connected xc7z020 with Cortex-A9 -> AXI-Lite -> FPGA -> Cortex-A9. It used the same quantized model, weights and 220 inputs as the direct RTL and CPU experiments and produced 2,420/2,420 matching reference logits.

| Same-board median | CPU only | Direct RTL system | Direct HLS system |
|---|---:|---:|---:|
| CPU-observed input, computation and output cycles | 33,712,986 | 5,269,242 | 580,617 |
| Nominal time at configured 650 MHz | 51.866 ms | 8.107 ms | 0.8933 ms |

The HLS path was ~9.08 times faster than this direct RTL path for this boundary and these implementations. They are not equally resourced architectures: the direct RTL whole system uses 8,550 LUTs, 930 FFs, 4 DSPs, 0 BRAM tiles; the HLS whole system uses 3,733 LUTs, 3,958 FFs, 72 DSPs, 46.5 BRAM tiles. The HLS input interface packs four signed bytes per AXI word; the RTL design writes one byte per 32-bit register. The system resources include PL logic for the processing-system/AXI integration but exclude hard PS resources.

Both CPU reference and accelerator runs report MMU and I/D caches disabled; they are not a representative optimized CPU baseline. CPU clock 650 MHz and FPGA clock 25 MHz are configured values, not independently measured, and the CPU PMU is not independently calibrated. Times include input writes, start/poll, and result reads, excluding JTAG, initial programming, preprocessing and postprocessing. CPU and HLS data use the same quantized graph and weights; no claim about dataset-level model accuracy. The HLS IP has no actual hardware cycle counter. Its 21,425–21,563-cycle latency is from 5-input C/RTL cosimulation, not measured board cycles.

Whole-system routed WNS +19.629 ns and WHS +0.043 ns with user constraints met. Whole-system synthesis took 266.722 s and implementation through bitstream 113.448 s; separate OOC HLS synthesis/cosim/implementation took 42.214/39.185/271.264 s. Timings overlap where stages ran concurrently and must not be added as if sequential. Agent development time is not established for inherited implementations.

HLS board runner ELF SHA-256 9a1f4fcfd0c64383fdc9fe69d6d5d64b5157c2feae4aebb792ae12d9b329a90b; bitstream SHA-256 614128bc7b001b42f09a9172db1bda356beb6c3a30d70270ba107227f5e3c294; fixture SHA-256 d6ddc5db5e1b5739e19957d3bfc42b36bea0ab7c31946ef11c2965f064fd67d2. Logs, reports and raw outputs are included. The board bitstream and input fixture remain on the remote host. Other tools and models remain separate, incomplete experiments.
