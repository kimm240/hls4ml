# ResNet-50 FINN MVAU RTL one-pixel test

The synthesized `MVAU_hls_1` IP from the one-image-calibrated ResNet-50 was simulated with one real intermediate input pixel from bus.jpg. The input weights were driven as an independent stream. Of 64 output values, **64 exactly matched** the generic Python graph; XSim reported 4,104 cycles versus an analytical 4,096 cycles. The simulation took 0.92 s after 4.32 s preparation; full-graph Python reference evaluation and initialization are separate.

This is one pixel from one input, not an entire convolution layer, complete network, stitched weight-streamer design, FPGA timing, or a result for the newer matched-calibration graph. The full expected feature map is 56×56; here `numInputVectors` is reduced for a single-pixel standalone stimulus while the same synthesized streaming IP is used.

The first attempt built the XSim shared library but failed while loading it with `basic_string::_M_construct null not valid`; loading the complete Vivado environment did not fix it. The generated RTL references a local threshold `.dat` file which was absent from the simulation directory. A first copy attempt used an incorrect path and copied no files; the corrected attempt copied the file and changed the process working directory to that simulation directory, and then passed. Both changes were applied together, so their independent causal contribution has not been isolated. The local process-wide `chdir` is an experimental workaround, not an upstream FINN fix or a thread-safe design.

See `mvau1_single_pixel_rtlsim.py`, `mvau1_single_pixel_result.json` and the three failure JSONs in this directory. Input, output and reference arrays and the synthesized IP remain on the experiment PC.

## Follow-up: isolate and fix initialization file handling

Five separate-process load/reset experiments found that providing the threshold file in the snapshot directory succeeds whether the process working directory is the snapshot or another directory. Providing it only in the external working directory also loads; providing it nowhere fails. This tests only load and reset, not numerical output, and is limited to this snapshot and XSim version.

The [FINN fork branch](https://github.com/kimm240/finn/tree/fix/hls-rtlsim-initialization-data) stages sibling HLS `.dat` files into the snapshot directory and rejects conflicting same-name files. Three unit tests failed before the change and pass after. The real MVAU RTL test was then rerun using that branch without manual file copying or `chdir`: 64/64 outputs matched and XSim recorded 4,104 cycles. No general guarantee is established for all HLS memory formats, arbitrary directories or simulator versions. See the `mvau1_init_path_isolation.*` and `mvau1_backend_fix_rtlsim.*` artifacts.
