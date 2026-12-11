# Generated testbench input precision

The Vivado testbench template, also used by the Vitis writer, reads decimal inputs using `atof` but stores them in `std::vector<float>`; the writer generates a matching `copy_data<float,...>` call. This rounds values to float before conversion to the model input type. For example, with `ap_fixed<64,32>` inputs, decimal `1.0000000002328306` (1 + 2^-32) became 1.0 in a generated MaxPool C simulation.

This branch changes the Vivado template input vector and writer-generated copy type to `double`. In a ZCU104 4x5x3, 5x5 stride-1 padded MaxPool microcase, two constant frames containing +/- (1 + 2^-32) yielded 0/120 exact expected outputs using the original float input path. The double-input modified testbench yielded 120/120 exact expected outputs in both C simulation and Verilog co-simulation. The latter run included HLS synthesis and took 52.07 s on the loaded host; baseline C simulation took 11.06 s. These are unit-case build times, not full-model or FPGA latency.

For this numerical comparison, both generated testbenches additionally set result-log stream precision to 17 digits, as tested separately in `fix/vivado-testbench-output-precision`; that formatting change is intentionally not included in this independent branch. The DUT and pooling kernel were unchanged. `double` does not preserve every possible arbitrary-width fixed-point input, especially at large magnitude. Further writer regressions and non-Vivado backends remain unverified. Original generated projects, fixtures, tool logs and results reside under `yolo/maxpool_micro_input_precision_*_20261211` in the original workspace; proprietary AMD tools are needed. No PR was sent.


## Generated writer integration check

Using a local hls4ml worktree based on `origin/main` with the same input template and writer edits, `generate_writer_integration.py` generated a four-element ReLU project via the Vitis writer, with `fixed<64,32>`, ZCU104 and a 10 ns target. The generated testbench contained both the double vector and the double copy call. The script separately adds output stream precision 17 to the generated testbench to expose the small difference; that separate output change is not part of this branch. C simulation, HLS synthesis and Verilog co-simulation passed, and all four values of 1 + 2^-32 matched the independently specified expected values in both C and RTL logs. The combined tool command took 43.29 s on a loaded host. This is a small generated-model integration check, not broad backend coverage or full-model verification. The script assumes the original workspace and a patched local worktree as its hls4ml import; AMD tooling and dependencies are not bundled.


## Automated regression

`test/pytest/test_vivado_testbench_input_precision.py` now generates a small Vitis ReLU project, writes the 1 + 2^-32 input, runs Vitis HLS C simulation, and compares the numerical output with the expected value. It adjusts result log precision in the generated testbench solely to isolate the input issue. It skips if `vitis_hls` is absent from PATH. On this host the unmodified Vivado template/writer failed with 4/4 mismatches (10.12 s wrapper wall time); the patched files passed (10.15 s). The baseline worktree's relevant template and writer matched `origin/main`. These are loaded-host test timings, not FPGA latency or agent development time.
