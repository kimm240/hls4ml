# Experimental DSE rollback instrumentation

This diagnostic-only build logs whether each loop band changed during DSE before an unsafe band is encountered. A queued test compares these events with the restored IR and native output for the mixed-loop example. Build and test results are pending. This adds logging to the explicit-status rollback prototype and does not prove general correctness, RTL behavior, or FPGA performance. Prebuilt MLIR/LLVM dependencies are reused. No PR was sent.
