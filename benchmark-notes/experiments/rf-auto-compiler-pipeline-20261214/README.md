# Experimental scripted RF ONNX → hls4ml host flow

One script starts from the original fixed-shape FP32 RF ONNX and runs QONNX shape inference, experimental automatic channels-last conversion, Gemm lowering, node naming, input-name adjustment, hls4ml configuration/conversion, code writing, native C++ compilation and 220-input host simulation. The individual transformations are programmatic; the script and compiler modifications were developed by an agent.

The branch combines three candidate hls4ml modifications: initializer shape lookup, optional BN-fusion guard, and Vitis float average-pooling padding. It also requires the separately archived [QONNX AveragePool patch](https://github.com/kimm240/hls4ml/tree/bench/qonnx-averagepool-evidence-20261214/benchmark-notes/experiments/qonnx-averagepool-20261214). This is an experimental model-specific workflow with a fixed input shape and an explicit input-name rule; it is **not evidence that unmodified tools or arbitrary ONNX models work**, and it does not create or run an FPGA system.

## Host results

- Original ONNX SHA-256: `3fe26cb226c1f7c1bfac3a161d1850ca84e61cc4c8f9e07ccd2a454f21323b9a`; it has 12 initializers and no `value_info` entries.
- On 220 inputs, generated hls4ml native C++ matched ONNX top-1 220/220 and had maximum absolute score error 5.7220458984375e-6. The whole scripted run took 17.303 s on a shared host, of which native compilation took 16.773 s; this is not independently measured agent development time.
- On a separate 4,400-input same-corpus subset, the generated C++ matched ONNX top-1 **4,400/4,400**, with maximum score error **9.059906005859375e-6**; both predicted 1,304/4,400 labels correctly. The data subset does not establish generalization.
- The native C++ timing includes ctypes/Python call and pointer conversion, and excludes input preparation and FPGA transfers. It is x86 host performance, not HLS RTL latency or a Zynq CPU measurement.

The FP32 model is an algebraically rewritten representation of the original RF model and is not bit-identical to the board's integer model. The 4,400-input result is not an RTL or board result. The hls4ml synthesis currently running uses the separately generated manual-pool-layout path; the automatic path's generated source has a different hash, so its physical result is not established. The Allo RTL simulation and routed IP are separate.

The scripts use the experiment machine's absolute workspace paths and require its datasets, weights, Vitis simulation headers and patched QONNX/hls4ml sources. Detailed stage and comparison measurements are in `result.json` and `fresh4400.json`; weights and datasets are not included. No PR has been opened.
