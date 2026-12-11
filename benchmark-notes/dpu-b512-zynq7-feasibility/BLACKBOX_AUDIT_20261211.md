# DPU B512 on xc7z020: netlist is not valid

An exploratory out-of-context synthesis of the DPUCZDX8G_VAI_v3.0 / DPUCZDX8G_v4_1_0 B512 RTL was attempted for `xc7z020clg400-1`. Vivado 2024.2 returned synthesis exit code 0 in 128.142 s, but a separate checkpoint audit (19.476 s) found **117 unresolved DSP48E2 black boxes**. Vivado reports that DSP48E2 is not supported by this Zynq part. Therefore the reported utilization omits unresolved logic and must not be used in the CPU/FINN/HLS/RTL resource table.

This concerns this specific DPU source, configuration and target, not every DPU version or every Zynq-7000 design. No functional DPU, bitstream, model inference, or latency result was produced. No attempt is made to treat the UltraScale+ DSP48E2 primitive as a drop-in Zynq-7000 DSP48E1 equivalent.

Original host artifacts: `rf/dpu_synthesis/b512_xc7z020_retry_20261211/{assessment.json,result.json,vivado.log,audit.log,utilization.rpt}` and `timing/dpu_b512_zynq7_retry.json`. Agent development duration was not recorded.
