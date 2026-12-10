# Partial FINN folding comparison

The legal/high-PE and PE=1 builds use the same five named MVAU nodes 4--8,
same input tensors, matrix dimensions and SIMD values. The HLS per-IP
estimates show:

| MVAU | High PE LUT | PE=1 LUT | High PE BRAM18 | PE=1 BRAM18 |
| --- | ---: | ---: | ---: | ---: |
| 4 | 366496 | 13039 | 0 | 163 |
| 5 | 207083 | 13298 | 0 | 170 |
| 6 | 388685 | 14463 | 0 | 170 |
| 7 | 238860 | 14721 | 0 | 177 |
| 8 | 445089 | 15334 | 0 | 185 |

The five low-PE standalone estimates sum to 865 BRAM18, compared with 624
available on the ZCU104 device. This is a severe fit risk, not a final
integrated resource report or proof of physical failure; HLS estimates and
later synthesis optimization can differ. Other blocks are not included.
The low-PE complete build remains in progress. No throughput, full-model
numerical correctness, RTL simulation, placed timing or latency claim is
made. compare.py extracts matching fields from ONNX and HLS XML reports in
the benchmark workspace; those large source artifacts are not bundled.
