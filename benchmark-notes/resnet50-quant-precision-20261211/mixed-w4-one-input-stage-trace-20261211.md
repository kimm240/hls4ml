# Mixed-W4 one-input conversion trace

For the one image where original mixed-W4 Brevitas and the final earlier FINN-rewritten CPU graph differed in top-1, the outputs were traced through saved intermediate graphs. All graph executions here use CPU; this is not an RTL test.

| Stage | Top-1 index |
| --- | ---: |
| Original Brevitas model | 706 |
| Exported QONNX | 791 |
| qonnx_to_finn | 791 |
| tidy_up | 791 |
| streamline | 706 |
| fork rewrite | 706 |
| im2col rewrite | 791 |
| global pool rewrite | 791 |

The first observed discrepancy already exists at the exported QONNX graph: its maximum score error versus Brevitas on this image is 0.199253. QONNX-to-FINN differs from exported QONNX by up to 0.205552, and the subsequent stage changes also alter predictions. The observation does not isolate a single broken exporter operation, prove a FINN bug, or generalize beyond this input. Numerical precision, input and operator-level details need further diagnosis. The hash-identified source data and scripts are at `resnet50_comparison/finn/quant4mixedpc_source_qonnx_trace_20261211/` and `quant4mixedpc_mismatch_trace_20261211/` on the benchmark PC. No FPGA result or PR.
