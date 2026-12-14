# FINN older ResNet-50 stitched-IP construction

The one-image-calibrated older FINN ResNet-50 graph reached a complete Vivado stitched-IP wrapper on `xczu7ev-ffvc1156-2-e` with a requested 10 ns clock. This graph is distinct from the later W6/A8 and W4/A8 comparisons.

- 125 standalone HLS IPs, 75 original RTL operators, 261 FIFO and 44 width-converter RTL adapters: 505 nodes.
- 124 corresponding constant input pairs matched between linked and synthesized graphs. FINN stream compatibility analysis reported zero mismatches.
- Isolated copies of complete code-generation parents were used; one reused IP identifier was recovered from its `component.xml`.
- Vivado stitch step: 1805.02 seconds; whole wrapper including staging: 1866.30 seconds on a shared host.
- Output: `resnet50_finn_wrapper.v` and stitched model metadata in remote `resnet50_comparison/finn/realcal_full_stitch_attempt_20261212/`.

This is IP stitching and packaging only: no top-level synthesis, implementation, placed/routed resource count, measured FPGA latency, or RTL functional verdict. Earlier analytical BRAM demand exceeded the device. FIFO depths of 2 are not validated for deadlock; CPU input transpose and system interfaces are outside the partition. Copies may reference original weight files, so this is not yet a portable archive. Wall times are neither agent development time nor inference latency.

A one-input whole-partition RTL/XSim correctness probe comparing to the matching QONNX candidate is queued behind other resource-intensive jobs. Its watchdog is 5 billion no-output cycles; this is a safety bound, not an expected latency. It may take a very long time or fail due to resources, simulation build issues, deadlock or non-equivalence. The queue does not establish a simulation result. See `resnet50_comparison/finn/realcal_full_stitched_rtlsim_20261212/`.

## Simulation source preflight

A post-stitch file-existence scan found all 1,697 entries in `all_verilog_srcs.txt` (1,658 Verilog and 39 SystemVerilog), the wrapper, and all 54 absolute .dat/.mem/.hex references found in copied memstream wrappers. These weights still refer to paths on the experiment PC; the artifact is not self-contained. This scan is limited to that generated source list and quoted absolute references in memstream wrappers. It does not check every transitive include, compile or simulate the design. Raw result: `resnet50_comparison/finn/realcal_full_stitch_attempt_20261212/simulation_source_preflight.json`.

## Whole-design XSim elaboration

XSim elaborated the complete stitched RTL and emitted a 166 MiB `xsimk.so` shared library. This establishes elaboration, not a functional simulation result, device fit, or timing. The initial runtime environment omitted the Vivado shared-library path. While preparing a fix, an active launcher file was edited and inadvertently started duplicate elaboration; that duplicate was stopped, while the original completed library and logs were retained. A separate job is queued with the corrected `LD_LIBRARY_PATH` and the existing compiled library. Whether XSim can initialize and complete a single inference, and whether it agrees with QONNX, remains unverified.

## 2026-12-14: compiled RTL execution and simulator speed probe

After restart, a new process loaded the existing whole-design XSim snapshot and the Vivado simulator kernel and began the single-input RTL run. At the time of this observation it remained running and had not produced a functional result or reported full-model cycles.

A separate session loaded the same snapshot, reset it and advanced 100 idle cycles without input stimulus in 0.786 s, about 127 idle cycles/s under shared load. Snapshot load took 4.64 s. This is simulator execution speed for a short idle interval, not inference latency, active-cycle speed, a whole-run estimate or device timing. Evidence: `resnet50_comparison/finn/realcal_full_rtlsim_idle_probe_20261214/result.json`. The active full simulation uses a separate process and snapshot.

## Verilator portability preflight

An independent Verilator 4.038 lint-only attempt on all 1697 stitched RTL sources failed before simulation: its parser reported unsupported parameterized classes in FINN's thresholding package and unsupported queue-related constructs in FIFO instrumentation, among subsequent syntax errors. This version cannot be used for this unmodified source set as attempted; it does not establish whether a current Verilator can simulate the design. No performance comparison or RTL correctness result follows from lint failure.

A newer OSS CAD Suite download is staged in the project workspace, pinned to release 2026-12-13 and SHA-256 `801cfa9a4b8c506c978dd8d719d001bcf6255685eb883cd13ca13903eea90925`. Installation and a lint-only retry are queued; success is not yet known. The existing XSim run remains active. Remote evidence: `realcal_verilator_preflight_20261214/`, `realcal_verilator5_preflight_20261214/` and `engines/oss-cad-suite-20261213/`.

The isolated OSS CAD Suite download verified against its published SHA-256 and reports Verilator `5.055 devel rev v5.054-614-g0207a7190 (mod)`. Its initial lint of the same source list failed on 40 parameter-before-declaration errors. A diagnostic retry with `-Wno-USEBEFOREDECL` progressed further but failed on missing `DSP48E2` and `floating_point_v7_1_19` simulation modules. The Vivado-provided floating-point RTL is protected; this preflight does not supply a bit/cycle-equivalent replacement or establish Verilator compatibility. Across the full source list, 107 wrappers instantiate that floating-point IP: 37 add, 37 multiply and 33 fixed-to-float. The existing XSim simulation remains the functional reference. Logs: `realcal_verilator5_preflight_20261214/{lint.log,lint_legacy_declaration.log}`.
