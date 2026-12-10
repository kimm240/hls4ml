## RF direct HLS static-bound variant: synthesis and native check

The fixed-bound variant's native C++ matched the same QONNX reference on all
2,420 values for 220 held-out RF signals, and Vitis HLS C simulation passed
five signals. HLS 2024.2 for xczu7ev-ffvc1156-2-e at 10 ns reports a static
latency estimate of 20,976 cycles, versus unknown in the original dynamic-
bound design. It also estimates LUT 15,980, FF 10,485, DSP 70, BRAM18 93,
versus original estimates 6,081 / 4,160 / 4 / 37. This is a different
synthesized architecture, not the same circuit with improved static analysis.
RTL co-simulation is pending, and actual AXI simulation can differ from HLS
estimates. Native checks are not proof of RTL correctness or device timing.
Full source and reports are in rf/direct_integer8_static_bounds_20261210.
