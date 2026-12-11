# DPU B512 on xc7z020: netlist is not valid

An exploratory out-of-context synthesis of the DPUCZDX8G_VAI_v3.0 / DPUCZDX8G_v4_1_0 B512 RTL was attempted for `xc7z020clg400-1`. Vivado 2024.2 returned synthesis exit code 0 in 128.142 s, but a separate checkpoint audit (19.476 s) found **117 unresolved DSP48E2 black boxes**. Vivado reports that DSP48E2 is not supported by this Zynq part. Therefore the reported utilization omits unresolved logic and must not be used in the CPU/FINN/HLS/RTL resource table.

This concerns this specific DPU source, configuration and target, not every DPU version or every Zynq-7000 design. No functional DPU, bitstream, model inference, or latency result was produced. No attempt is made to treat the UltraScale+ DSP48E2 primitive as a drop-in Zynq-7000 DSP48E1 equivalent.

Original host artifacts: `rf/dpu_synthesis/b512_xc7z020_retry_20261211/{assessment.json,result.json,vivado.log,audit.log,utilization.rpt}` and `timing/dpu_b512_zynq7_retry.json`. Agent development duration was not recorded.

## Historical Zynq-7000 support and follow-up

The [February 2021 PG338 v3.3](https://device.report/m/8aa6f50996c671c1e99807468a2e31b2d38351d22efe4cd13c07c1ea614e0296.pdf) explicitly lists Zynq-7000 support. [AMD's later revision history](https://docs.amd.com/r/4.0-English/pg338-dpu/Revision-History) records its discontinuation in July 2021. [AMD's compatibility table](https://vitisai.docs.amd.com/projects/gen1/en/latest/docs/misc/version_compatibility.html) associates Vitis AI 1.3 / DPU 3.3 with Vivado 2020.2; the available host has Vivado 2024.2, so its compatibility with this older encrypted IP is unverified.

The official [Vitis-AI v1.3 source tree](https://github.com/Xilinx/Vitis-AI/tree/v1.3/dsa/DPU-TRD/dpu_ip) contains DPUCZDX8G 3.3. A separately timed download of 24 IP files was completed and checksums recorded on the original host. A new xc7z020 B512 IP catalog and synthesis run configured the requested architecture and generated fingerprint `0x100002076010200`, but failed after 39.667 s because Vivado 2024.2 could not decrypt the official 2020.2-encrypted RTL (`xilinx_2016_05`). No valid synthesis, DPU execution or latency resulted. This is an observed tool/IP compatibility failure, not proof that the design cannot work with its originally supported toolchain. Only Vivado 2024.2 is installed on this host; a 2020.2 installation remains to be obtained through AMD.

## Legacy fingerprint compilation with the currently installed Vitis AI compiler

The stratified-calibration quantized RF model was compiled with the generated DPU 3.3 fingerprint `0x100002076010200` inside the existing Vitis AI container. The compiler reported `XCOM_INVALID_TARGET`: its supported targets include DPUCZDX8G ISA1, but not the requested ISA0. No compiled xmodel was produced. The first compiler wrapper nevertheless returned process status 0 after the internal compiler aborted, so its timing record's `completed` state describes process exit only and must not be interpreted as a valid compile. A separate checked retry required a nonempty output and no fatal/crash marker; it correctly failed, with 0.207 s elapsed. This is a compiler version compatibility result, not model or board inference.

Original host evidence: `timing/rf_dpu33_model_compile{,_checked}.{json,log}` and `rf/compile_rf_dpu33_checked.sh`. A matching historical compiler and Vivado 2020.2 are still needed to test the historical stack.


The [AMD image-version documentation](https://xilinx.github.io/Vitis-AI/3.0/html/docs/reference/docker_image_versions.html) identifies `xilinx/vitis-ai-cpu:1.3.411` for Vitis AI 1.3. The official historical image download is in progress; an independent, output-validated compile using that image is queued after the download. This does not address the separate Vivado 2020.2 installation or establish board execution.
