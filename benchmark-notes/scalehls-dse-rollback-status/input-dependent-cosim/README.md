# Input-dependent DSE fallback RTL co-simulation

The source reads each row's initial first element and adds it to every original element in that row. Three transactions have different signed inputs and different expected outputs. The experimental ScaleHLS DSE emits the rollback remark for the unsafe prefix, then produces the included HLS C++.

Vitis HLS 2024.2 targets xc7z020-clg400-1 at 40 ns. Native C++ and C simulation passed; Verilog XSIM C/RTL co-simulation checked all 3,072 outputs and passed. RTL latency and interval were 1,072–1,073 cycles; total 3,218 cycles. HLS estimates are 261 LUT, 102 FF, 0 DSP and 0 BRAM18, not post-route resource counts. Stage wall times under concurrent load: C simulation 15.89 s, HLS synthesis/export 43.81 s, RTL co-simulation 32.77 s.

This is a small constructed kernel, not the RF model, a physical board run, or proof for arbitrary inputs. The script uses the prior workspace and experimental compiler; the HLS config, generated design, testbench, result and reports are included. No PR was sent.
