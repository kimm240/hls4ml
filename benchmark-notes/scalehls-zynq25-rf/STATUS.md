# ScaleHLS-generated RF, Zynq-7020 follow-up

The full RF graph was generated using the experimental stable-local-read guard, nested reduction and classifier loop interchange. The previously generated native C++ matched all 2,420 logits for 220 RF inputs and all 352 logits for 32 synthetic inputs. ScaleHLS optimization took 160.912 seconds and native compilation 29.684 seconds in that earlier run. Those were host results, not hardware.

After the host reboot, a fresh HLS run targets xc7z020clg400-1 at 40 ns. Vitis HLS 2024.2 C simulation passed 5 inputs and 55 outputs; its log reports 16 seconds for csim. HLS synthesis and C/RTL co-simulation are running. No generated RTL correctness, FPGA resource use, latency, or board result is yet claimed.

This is an experimental compiler branch and changed loop order, not stock ScaleHLS. Agent development wall time was not measured. Source and logs on the original host are under `rf/scalehls_stable_read_fc_interchange_20261210/rf_full_hls_zynq25_retry_20261211`; the stage wrapper is `timing/scalehls_rf_zynq25_retry.json`. Phase observation began after C simulation and synthesis had started, so its first-observed timestamps must not be treated as exact stage start times.
