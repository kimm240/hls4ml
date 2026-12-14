# RF Allo-generated HLS: outer-loop scheduling experiment

This is an agent-guided change to generated HLS C++, not an Allo upstream fix or a purely compiler-generated result. It uses the related FP32 square-pooling / expanded-dense RF model; it is not bit-identical to the integer RF model previously run on the board. The patch changes only five outer `l_cout*` pipeline directives from `II=1` to `off`; inner directives are retained.

## Reason and evidence

The original run remains active. In its completed first convolution loop, Vitis HLS 2024.2 logged memory-port-limited stores to array `v3` at `kernel.cpp:91` (HLS 200-885), followed by target II 1 / final II 64 for `l_cout`. That loop's scheduling alone took 837.73 s. The report is partial; the complete original design is not yet synthesized.

The agent-generated alternative leaves computations and data unchanged at C++ level. Its C simulation passed 33 output-score checks across three inputs at tolerance 1e-4 (16.93 s wall time on a shared host; original C simulation 15.20 s). This is not RTL validation. Its partial synthesis report for the first transformed loop reports II 3, but the loop structure changed, so these II values do not alone establish end-to-end speedup.

The alternative completed HLS synthesis and IP packaging in 85.00 s wall time on the shared host. The **pre-route HLS estimates** were latency 19,094 cycles (0.764 ms at the requested 40 ns), 42,227 LUT, 80,817 FF, 68 DSP and 133 BRAM18. They are estimates, not post-route use, timing closure, board execution, or C/RTL co-simulation results. The estimate is close enough to device capacity that physical implementation remains an open question. C/RTL co-simulation passed for the three test inputs; the out-of-context implementation has since completed.

## Reproducibility

Workspace: `/home/user/ai-toolchain-benchmark-20261208/engines/`. Baseline folder `allo-rf-squarepool-hls-20261214/`; separate alternative `allo-rf-squarepool-outerpipeoff-20261214/`. Apply `outer-pipeline-off.patch` only to the matching generated `kernel.cpp`; input kernel SHA-256 `a2301a614b1de8d170ca95ce1bd8340a9802fc2604433f6d6f01281758271b14`, patched SHA-256 `c8d73a91596247d3895f80fb9ce7eb0f92c7ab223ac67d1662139770c45d7f06`. The testbench and generated model/weights remain in the workspace. Target `xc7z020clg400-1`, requested clock 40 ns, Vitis HLS 2024.2. Inspect `setup.json`, `csim.log`, `csim_time.txt`, `status.txt`, `forward/hls/syn/report/forward_csynth.rpt` and `cosim_status.txt` for subsequent results.

No independent agent development duration was measured for this modification; setup script execution time is not a substitute.


The original version was still running after more than 78 minutes when the alternative finished; it had not produced a complete report, so no final baseline build-time or resource comparison is available. This comparison concerns different scheduling directives for a related FP32 model and is not an independent-agent development-time measurement.


The HLS implementation run completed after successful C/RTL co-simulation.


The complete C/RTL co-simulation passed, including the RTL simulation and C post-check; the implementation run started afterward.


A separate 220-input C simulation completed using the saved PyTorch FP32 outputs from the earlier square-pool experiment. The input and reference-output hashes were checked against the earlier run before execution; testbench and preparation code are `tb220.cpp` and `prepare220.py`. This is host C simulation, not 220 RTL or board inferences. The scripts use local absolute paths and the data are not included in this branch.


The 220-input C simulation passed: top-1 agreement with PyTorch was 220/220; 125/2,420 scores were exactly equal, maximum absolute error was 7.62939453e-6, mean absolute error was 6.78954073e-7, and no score exceeded 1e-4. Build plus C simulation took 58.27 s wall time under shared load. These are not FPGA inference times and do not extend the three-input RTL co-simulation to 220 samples.


## Completed C/RTL co-simulation

Vitis HLS 2024.2 XSim co-simulation passed all 33 output checks for three input frames at absolute tolerance 1e-4. The report gives Verilog transaction latency min/avg/max **19,064 cycles**, interval **19,065 cycles**, and total three-transaction execution **57,194 cycles**. At the requested 40 ns period, 19,064 cycles correspond nominally to **0.76256 ms per transaction**. This is RTL core simulation, not on-board end-to-end latency; the target clock has not yet been confirmed by routing. The complete co-simulation invocation took **315.04 s wall time** on the shared host, distinct from simulated inference latency. Artifacts: `forward/hls/sim/report/forward_cosim.rpt`, `cosim.log`, `cosim_time.txt` and `cosim_status.txt`. Implementation subsequently completed; see the post-route result below.

## 220-input RTL expansion in progress

A separate C/RTL co-simulation for all 220 inputs has been prepared in remote `allo-rf-squarepool-outerpipeoff-cosim220-20261214/`. The input and expected-output hashes match the earlier FP32 reference. Its resource guard allowed execution; C simulation and HLS synthesis completed, and C/RTL co-simulation is running. The environment-specific launcher is `launch_cosim220.sh`; this is active work, not a completed RTL result.

For the 220-sample subset, PyTorch FP32 accuracy against the provided labels was 63/220. The C-sim predictions match its top-1 on all 220 samples, so their accuracy on those same labels is also 63/220. The subset and original model must not be treated as a generalization result; the 220-input RTL run has not completed.

## Same FP32 model on remote x86 CPU

On the remote AMD Ryzen 7 5700G, PyTorch 2.14.1 CPU, one pinned thread, 20 warmups and 1,100 measured forward calls (220 inputs × five repeats) produced median **0.132985 ms**, p05 0.1224895 ms, p95 0.1482695 ms. The saved weights and input hashes match the prior FP32 experiment and outputs matched its saved PyTorch reference exactly for the 220 inputs. Timings cover the model forward call and Python/PyTorch dispatch; they exclude data loading, tensor creation and preprocessing. The host was shared with FPGA tool jobs.

This is a different x86 processor from the Zynq CPU. The FPGA number above is simulated core latency at an unverified requested clock and excludes transfers. Their boundaries and devices differ; do not present their ratio as a controlled CPU–FPGA speedup. Run code is `cpu_benchmark.py`; detailed results and individual call timings are on the remote PC in `engines/allo-rf-squarepool-fp32-cpu-benchmark-20261214/`.


The separate 220-input HLS synthesis and IP packaging invocation took 92.30 s wall time under concurrent load. The subsequent C/RTL run has begun its testbench instrumentation and is not yet a passing result. The earlier 3-input version's implementation has reached global placement but has no final utilization or timing report yet.

## Completed out-of-context implementation

Vivado 2024.2 routed the HLS IP for `xc7z020-clg400-1`. The implementation invocation took **616.33 s wall time** on the shared host, separate from 85.00 s HLS synthesis and 315.04 s C/RTL co-simulation. The completed HLS implementation report gives **24,798 LUT, 26,832 FF, 68 DSP and 133 BRAM18 equivalents**; the Vivado utilization report shows 66 RAMB36 plus 1 RAMB18, or **66.5 block RAM tiles**.

The requested period was 40 ns, post-route critical period 26.631 ns, internal setup WNS **+13.369 ns**, hold WHS **+0.035657 ns** and 0 unrouted nets. At the requested 40 ns, the previously measured 19,064 cycles are nominally 0.76256 ms for the IP transaction. This is an out-of-context implementation with interface port placement/timing limitations: it does not include CPU, AXI infrastructure, board constraints, transfer, system timing closure or hardware execution. The separate 220-input RTL co-simulation remains in progress.

Artifacts: `forward/hls/impl/report/verilog/export_impl.rpt`, `forward/hls/impl/verilog/project.runs/impl_1/bd_0_wrapper_timing_summary_routed.rpt`, `bd_0_wrapper_route_status.rpt`, `bd_0_wrapper_utilization_placed.rpt`, `impl.log`, `impl_time.txt` and `impl_status.txt`. Placement utilization and the HLS export resource summary agree on the totals reported here.
