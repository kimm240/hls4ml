# 1,024-element serial ReLU: intermediate HLS report

The model-specific serial-loop `nnet::relu` candidate was instantiated with 1,024 FP32 inputs and outputs, fully partitioned arrays, `reuse_factor=64`, xc7z020-clg400-1 and a requested 40 ns clock under Vitis HLS 2024.2. C simulation passed three deterministic vectors / 3,072 values. At this snapshot HLS had generated RTL and a synthesis estimate report, but the `csynth_design` command had not yet returned and C/RTL co-simulation had not run; this is not a final job pass.

Intermediate estimates: 2,840 LUT, 56 FF, 0 DSP and 0 BRAM18, estimated period 23.608 ns, 1,026-cycle latency and 1,024-cycle interval. RTL generation reports one floating comparator and one large input selector, and an estimated maximum fanout of 32,800. The previous parallel full-model generation reported 1,024 floating comparators for a ReLU of this width, but its full synthesis failed, so this is not a controlled complete-model resource comparison. No placement, route, board fit or physical timing is shown. The standalone unit exposes fully partitioned arrays and is not a usable board interface by itself. The full RF dataflow system may have different scheduling, storage and timing.

The job was still running with an 8 GiB virtual-memory cap at this snapshot; its eventual co-simulation is configured for three vectors. Remote evidence: `rf/hls4ml_squarepool_fp32_20261214/relu_serial_1024_unit_20261214/{run.log,status.txt,kernel.cpp,tb.cpp,run.tcl,prj_serial/solution1/syn/report/relu_kernel_csynth.rpt}`. The separate full-model candidate remains queued.

## Follow-up: HLS synthesis completed

The same run subsequently logged `Finished Command csynth_design` after 25 minutes 14 seconds. The resource, clock and latency values above remain HLS estimates. C/RTL co-simulation then started and was still running at this update; there is no RTL pass or latency measurement yet. This unit's 1,024 separately partitioned float inputs and outputs are not a practical standalone board pin interface.
