# Static transpose ONNX integration tests, version 2

Two real ONNX Transpose model tests were added to verify that enabling the experimental `StaticTranspose` option for `io_stream` and passing a non-boolean value fail with clear `ValueError` messages. Together with index mapping, default and opt-in ONNX generation, and Vivado/Vitis host prediction tests, 15 tests passed in 14.069 s wall on the loaded workstation with Vitis 2024.2 environment configured. These tests exercise rejection using actual conversion rather than only mock configuration objects.

This does not validate unsupported streaming transpose, general model compatibility, full upstream CI, complete RF HLS synthesis, RTL or FPGA execution. The wall time is the test command, not agent development time.

With `XILINX_HLS` unset, the same suite completed with 11 passed and 4 skipped in 0.745 s command wall; the four ONNX prediction tests are skipped because vendor headers are unavailable, so this run does not prove host compilation without the vendor environment.
