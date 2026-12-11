# Experimental DSE rollback status handling

This incremental patch replaces the prototype's IR attribute used to report an unsafe loop with an explicit boolean output parameter. It avoids collisions with input IR attributes and preserves propagation of other failures.

The patch is based on the preceding experimental DSE rollback and guard patches. Its isolated build and subsequent mixed-loop and RF validation are now running; results are pending. No claim is made about its correctness, full-model behavior, RTL or FPGA execution. No PR has been sent.

The isolated source build completed in 288.49 s. A mixed-loop native case exercised the rollback and matched 1,024/1,024 outputs. Full RF validation subsequently completed; see below. No general program, RTL, FPGA or upstream-readiness claim follows. See `build_result.json` and `mixed_result.json`.

A stronger mixed-loop test passed: an imperfect safe band changes IR under the standalone transform, the full DSE emits the rollback remark and restores matching IR after removing known metadata, and 1,024 native outputs match. This does not directly show DSE transformed the first band before rollback and does not compare hardware metadata. See `stronger-test/`. Full RF validation subsequently completed; see below.

The full RF frontend was optimized without triggering fallback and generated native C++ matched 2,420/2,420 real and 352/352 synthetic scores. DSE optimization took 127.68 s and the native verification step 37.72 s under concurrent load. These are not FPGA inference times or agent development times. The mixed case, not the RF case, exercises fallback. See `result.json`.

A separate instrumented build subsequently confirmed that, on the stronger mixed-loop case, DSE actually changed the first band before rejecting the second and restoring the function; 1,024 native outputs matched. This is one diagnostic case and excludes hardware metadata from the IR comparison. See `bench/scalehls-dse-rollback-diagnostic` under `benchmark-notes/scalehls-dse-rollback-diagnostic/`.

The small constructed mixed-loop result also passed Vitis HLS 2024.2 C simulation and Verilog C/RTL co-simulation on xc7z020 at 40 ns: 1,024 checked values and one RTL transaction at 2,098 cycles. HLS estimates 461 LUT / 166 FF / 1 DSP / 0 BRAM18 before implementation. This is not full RF, a board run or routed timing. See `mixed-hls-cosim/`.

An additional input-dependent mutable-prefix case exercised DSE rollback and passed native, HLS C, and Verilog RTL co-simulation for three distinct signed inputs: 3,072/3,072 values matched. Simulated latency and interval were 1,072–1,073 cycles at the 40 ns target; HLS estimated 261 LUT / 102 FF / 0 DSP / 0 BRAM18. This is a small case, not RF model or routed board performance. See `input-dependent-cosim/`.
