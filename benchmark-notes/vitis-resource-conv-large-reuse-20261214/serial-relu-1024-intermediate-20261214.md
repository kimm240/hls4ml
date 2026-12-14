# 1,024-element serial ReLU: intermediate HLS report

The model-specific serial-loop `nnet::relu` candidate was instantiated with 1,024 FP32 inputs and outputs, fully partitioned arrays, `reuse_factor=64`, xc7z020-clg400-1 and a requested 40 ns clock under Vitis HLS 2024.2. C simulation passed three deterministic vectors / 3,072 values. At this snapshot HLS had generated RTL and a synthesis estimate report, but the `csynth_design` command had not yet returned and C/RTL co-simulation had not run; this is not a final job pass.

Intermediate estimates: 2,840 LUT, 56 FF, 0 DSP and 0 BRAM18, estimated period 23.608 ns, 1,026-cycle latency and 1,024-cycle interval. RTL generation reports one floating comparator and one large input selector, and an estimated maximum fanout of 32,800. The previous parallel full-model generation reported 1,024 floating comparators for a ReLU of this width, but its full synthesis failed, so this is not a controlled complete-model resource comparison. No placement, route, board fit or physical timing is shown. The standalone unit exposes fully partitioned arrays and is not a usable board interface by itself. The full RF dataflow system may have different scheduling, storage and timing.

The job was still running with an 8 GiB virtual-memory cap at this snapshot; its eventual co-simulation is configured for three vectors. Remote evidence: `rf/hls4ml_squarepool_fp32_20261214/relu_serial_1024_unit_20261214/{run.log,status.txt,kernel.cpp,tb.cpp,run.tcl,prj_serial/solution1/syn/report/relu_kernel_csynth.rpt}`. The separate full-model candidate remains queued.

## Follow-up: HLS synthesis completed

The same run subsequently logged `Finished Command csynth_design` after 25 minutes 14 seconds. The resource, clock and latency values above remain HLS estimates. C/RTL co-simulation then started and was still running at this update; there is no RTL pass or latency measurement yet. This unit's 1,024 separately partitioned float inputs and outputs are not a practical standalone board pin interface.

## C/RTL vector-generation failure and retry

The first C/RTL run failed before RTL simulation during C test-vector generation after 18 minutes 49 seconds, with `Error on TV file`; the original co-simulation report is FAIL. The launcher had a 1,024 open-file limit. In an independent copy of the generated simulation tree, rerunning the same `cosim.tv.exe` under the 1,024 limit failed; `strace` captured `openat` on input vector file 1021 returning `EMFILE` (too many open files). Under an 8,192-file limit the same generated C testbench executable exited 0 and checked 3 vectors / 3,072 values. This isolates the first failure to file exhaustion in test-vector generation, not an observed RTL mismatch.

The original synthesis project is being retried with `cosim_design -rtl verilog` only and open-file limit 8,192, retaining the 8-GiB virtual-memory cap. Its separate status is `retry_status.txt`; the first FAIL report and log remain preserved. The higher-limit C testbench result is not an RTL pass. Retry has started; no final RTL outcome yet. Evidence: `relu1024_fd_probe_20261214/{limit1024.strace,limit1024.log,limit8192.log}` and `relu_serial_1024_unit_20261214/{cosim_initial_failure.rpt,retry_cosim.tcl,retry_cosim.sh,retry.log}` under the RF experiment workspace.

On the live 8,192-file-limit retry itself, HLS subsequently reported `Starting C TB testing` followed by `PASS 3 vectors 3072 values`, and advanced to generating the RTL testbench. This independently confirms the retry passed the previously failing C vector-generation phase. It is still not a C/RTL co-simulation pass; XSim and output checking remain pending.
