# 64-element transpose HLS microbenchmark

With identical signed 16-bit 64-element transpose, testbench, fully partitioned arrays, xc7z020clg400-1, 40 ns target and Vitis HLS 2024.2:

| Case | C simulation | HLS compile including IP packaging | HLS-estimated resources | HLS-estimated latency |
| --- | --- | --- | --- | --- |
| Generic hls4ml transpose | 5/5 samples, 320/320 outputs pass | 48.743 s | 0 LUT, 0 FF, 0 DSP, 0 BRAM | 0 cycles |
| Explicit static assignments | 5/5 samples, 320/320 outputs pass | 47.546 s | 0 LUT, 0 FF, 0 DSP, 0 BRAM | 0 cycles |

The synthesis estimate treats both standalone permutations as wiring. This is not post-route hardware, not end-to-end inference, and no meaningful performance advantage is established from one timed run. Other workloads and the full 1,024-element RF transpose remain under separate synthesis. Tool runtime includes IP packaging and concurrent jobs; the 1.197 s difference is not an agent development time or reliable speedup estimate.

To rerun the scripts outside the original host, adapt absolute paths, install Vitis 2024.2, and copy a generated hls4ml project's `firmware/nnet_utils` into the working directory. Original evidence: `timing/transpose64_{original,static}_{csim,csynth}.{json,log}` and `rf/transpose64_hls_20261211`.
