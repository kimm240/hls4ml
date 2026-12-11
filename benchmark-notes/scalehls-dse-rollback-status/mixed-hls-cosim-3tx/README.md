# Three-transaction mixed-loop RTL co-simulation

This test uses the same generated small mixed-loop design as the sibling `mixed-hls-cosim` experiment. The testbench initializes three inputs differently, invokes the function three times, and checks 3,072 output elements. The design itself overwrites its input array, so these do not exercise input-dependent arithmetic.

Vitis HLS 2024.2 Verilog XSIM co-simulation on xc7z020-clg400-1 with target clock 40 ns passed all checks. Reported per-call latency and call interval were both 2,098–2,099 cycles; total execution was 6,296 cycles. These are simulation cycles, not post-route timing, board latency or full RF model performance. C simulation took 15.45 s, HLS synthesis and export 43.54 s, and RTL co-simulation 32.95 s under shared load. See `result.json`, `prefix_cosim.rpt`, the testbench and script. No PR was sent.
