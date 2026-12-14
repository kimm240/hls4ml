# Experimental QONNX AveragePool channels-last support

The stock QONNX channels-last transformation handled the RF model's Conv operators but left an AveragePool in channels-first layout across a reshape; hls4ml then rejected that operator. This candidate adds a versioned channels-last AveragePool wrapper and registers it so the existing transformation can insert the required transposes automatically.

`qonnx-averagepool.patch` is an **archive of changes to QONNX**, not a change to the hls4ml code tree. It applies cleanly to QONNX commit `4c1f9b4452bb90e743f3bd7e182603fa5096af06` and has SHA-256 `7deed56ec34f368cadb63cc54167f33f9720490f1e473808fd6e2da25c04a344`. The QONNX fork was not available through the connected GitHub app, so this patch is saved in the user's hls4ml fork for review; no QONNX fork or PR is claimed.

## Validation

- Six focused transformation tests cover 1D and 2D inputs, asymmetric padding, stride, ceiling mode, count-include-pad, batch size two, default attributes and ONNX opsets 11, 13 and 19. Baseline: 3 failed, 3 passed; candidate: 6 passed.
- One existing QONNX channels-last residual regression passed with the candidate. This is not the complete upstream test suite.
- On the actual RF model, automatic channels-last transformation matched original ONNX CPU top-1 for 220/220 inputs with maximum score error 5.7220458984375e-6. A subsequent Gemm lowering also passed 220 inputs.
- With two separate hls4ml fixes and these graph changes, the generated hls4ml host C++ matched ONNX top-1 220/220. Its 2,420 host scores were bitwise equal to the previously tested manual-pool-transpose path. The generated C++ source hashes differ, so the separate HLS synthesis currently running for the manual path is not evidence that this automatic path has synthesized.

The ONNX initializer metadata and Gemm lowering still require explicit steps; this is not an unmodified, fully automatic ONNX-to-FPGA flow. The candidate supports concrete 3D/4D shapes for shape inference, uses ONNX Runtime via the existing QONNX wrapper, and needs broader review of symbolic shapes, additional operator versions and unsupported attributes before contribution. Neither FPGA timing nor RTL correctness follows from these host results.

Apply the patch from a clean QONNX checkout, run its included test with the project's Python dependencies, and use the included experiment scripts with the remote dataset and hls4ml integration worktree. Local worktree and logs: `/home/user/ai-toolchain-benchmark-20261208/upstream/qonnx-worktrees/averagepool-channels-last-20261214/` and `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/`. No PR has been opened.
