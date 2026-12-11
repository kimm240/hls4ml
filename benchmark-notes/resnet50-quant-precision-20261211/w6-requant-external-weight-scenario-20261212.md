# W6/A8 Requant plus external weight stream: analytical scenario

For the W6/A8 FINN graph using Requant, changing 54 MVAU node attributes from internal storage to `external` reduces the report's modeled BRAM18 total from 12,551 to 98. **This is an attribute-only analytical scenario, not a completed architecture or evidence of physical fit.** All 17 Requant nodes have unimplemented zero resource estimates, and the model excludes external-weight DMA, buffering, interconnect, memory controllers and related resources.

Under one explicit no-cache assumption—replaying each complete layer's weights for every input vector—the summed raw payload is approximately 3.097 GB per inference. Protocol overhead, bus width padding and memory inefficiency are excluded. Other schedules can reuse weights, so this is not a universal bandwidth lower bound; neither actual bandwidth nor latency has been measured.

As a first hardware check, a job is queued to generate and synthesize the actual W6 model's 64x64 `MVAU_hls_1` with an external weight stream, then compare one model-derived intermediate position in RTL simulation against the generic CPU graph. It excludes a DDR/AXI/DMA system and cannot establish full-model correctness or throughput. The node's attributes were inspected: UINT8 input, INT6 weights, SIMD=1 and PE=1. This run is pending. The input and intermediate graph are from the Requant experiment, which already has observed numerical differences on some inputs.

Artifacts and status: benchmark PC `resnet50_comparison/finn/w6a8_requant_external_estimate_20261212/` and `w6_requant_external_mvau_rtlsim_20261212/`. No PR.
