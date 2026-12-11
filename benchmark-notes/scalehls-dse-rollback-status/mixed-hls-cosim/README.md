# Mixed-loop rollback: HLS and RTL co-simulation

This is the small constructed mixed safe/unsafe loop case, not the full RF model. Experimental ScaleHLS DSE fallback generated `design.cpp`; Vitis HLS 2024.2 targeted xc7z020-clg400-1 at 40 ns.

- C simulation: 1,024/1,024 outputs match.
- Verilog XSIM C/RTL co-simulation: pass for one transaction, 2,098 cycles; interval is unavailable with only one transaction.
- HLS synthesis estimate: 2,102 cycles, 461 LUT, 166 FF, 1 DSP, 0 BRAM18. These are pre-implementation estimates; target period is not a routed timing result.
- Stage wall times under concurrent load: C simulation 16.34 s, HLS synthesis and IP export 46.82 s, co-simulation 35.25 s.

The C++ design, testbench, HLS config, scripts and reports are included. This does not prove correctness for other loops, the full RF model, a physical board, or general FPGA performance. `run.py` expects the original workspace layout. The AMD ROSS hls-run-flow skill was followed for staged execution and cosim prerequisites. No PR was sent.
