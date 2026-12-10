# Experimental nested parallel reduction handling

This is an experimental combined patch against ScaleHLS baseline b69f334. It extends the separately tested private-reduction prototype to permit sequential affine loops between one enclosing static zero-based, unit-step parallel loop and a reduction. It also includes the separate non-affine QoR conservative scheduling patch, required by the RF model's threshold accesses. More than one enclosing parallel loop or unsupported bounds are rejected; this is deliberately limited and is not a general proof of correctness.

An independent small nested-FC input was lowered and translated, and generated native C++ matched 1,100 deterministic values. Original and loop-interchanged small FC controls also passed their native tests; a nonzero starting index was rejected. With 16 source-read-only globals manually marked constant, preprocessing and reduction materialization completed for the original RF model. The full RF DSE and generated-output comparisons were started, not completed at the time of this note. These preliminary checks do not demonstrate whole-model correctness, RTL correctness or hardware timing. A small nested-FC RTL co-simulation subsequently passed, as described below.

The one-output FC shape remains a DSE segmentation fault in both baseline and earlier private prototype. Inputs, user datasets and toolchain are local prerequisites. Scripts embed benchmark paths and process IDs. The patch is stored in the user's hls4ml fork because a ScaleHLS fork was unavailable; no upstream PR was opened.

## Nested small-FC RTL result

Vitis HLS 2024.2 C simulation, synthesis and XSim Verilog co-simulation passed 100 deterministic inputs and 1,100 checked outputs for the generated nested-FC kernel. Target `xczu7ev-ffvc1156-2-e`, requested 10 ns period; XSim reported 22–23 cycles per transaction. HLS estimated 2,934 LUT, 1,999 FF, 45 DSP, and zero BRAM18, excluding external memories and interconnect. The combined flow took 102.18 seconds on the shared host. This result covers the small nested example only; no post-route timing, board runtime or full RF model correctness has been established. Whole original RF optimization and subsequent generated-output validation remain pending.

## Verifier retry

The first attempt to verify full-model generated C++ stopped before compilation: a previous edit accidentally placed the failure-status check immediately after writing the initial `compiling` state. Thus that attempt produced no model output and establishes neither a pass nor a numerical mismatch. The check was moved to the end of the shared verifier, its location checked, and a new full compilation and 220+32 input comparison were started. Check the local `rf/scalehls_integer8_private_v2_lower_20261210/rf_patched_native_result.json` and `native_queue.json` for their current actual states. The failed pre-fix status was retained separately. This orchestration issue did not launch FPGA synthesis.

## Full RF generated-output check

After fixing the premature verifier gate and rerunning, the original binary-threshold RF graph generated with this nested-reduction/QoR prototype still failed numerical equivalence: 0/2,420 outputs matched on 220 RF inputs (max absolute error 191,175), and 0/352 on 32 synthetic inputs (max error 697,366). Unlike the earliest failure, the eleven outputs are not all identical, but other errors remain. The verification result is authoritative; the conditional HLS synthesis job recorded `not_started`. A first-layer intermediate trace using instrumented native generated and reference C++ is running to locate the earliest discrepancy. These results do not establish FPGA execution, timing, or successful full-model conversion.
