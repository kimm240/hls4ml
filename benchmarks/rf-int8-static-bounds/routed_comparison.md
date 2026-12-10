## RF INT8 static-bound vs dynamic-bound direct HLS: routed OOC results

Both are agent-written full-model HLS implementations of the same FINN
INT8 graph/weights, tested against QONNX on the same five held-out inputs,
target xczu7ev-ffvc1156-2-e and 10 ns. Their AXI interfaces and testbench
structure are comparable, but static specialization changes the generated
hardware architecture; this is not a compiler-only static analysis of the
same RTL. The HLS-driven Vivado implementation is out-of-context and excludes
CPU quantization and full-system traffic.

| Design | Verilog C/RTL latency | Routed LUT | FF | DSP | BRAM tiles | OOC WNS | Implementation invocation wall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dynamic bounds | 252,353–252,378 cycles | 2,858 | 3,922 | 4 | 16.5 | +4.410 ns | 362.11 s |
| Static bounds | 20,993–21,018 cycles | 5,845 | 6,196 | 72 | 29 | +2.890 ns | 531.58 s |

HLS estimated static latency at 20,976 cycles; dynamic top latency was
unknown. Static RTL simulation min/avg/max are 20,993/20,998/21,018 cycles.
All 55 RTL outputs match QONNX in both tests; the native implementations each
matched 2,420 QONNX values on 220 signals. This is not exhaustive RTL coverage.
Both OOC implementations have an unset HD.CLK_SRC warning; no port delays,
integrated clock-tree timing, board execution, power or system throughput is
established. Invocation times include implementation reporting and packaging,
and were run on a shared host; they are not independent agent development time.
Report paths: rf/direct_integer8_{finn_matched,static_bounds}_20261210/
rf_integer8/hls/impl/verilog/report/.
