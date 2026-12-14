# Serial ReLU: 16-element RTL smoke comparison

On Vitis HLS 2024.2, target xc7z020-clg400-1, 40 ns, the unchanged and serial-loop candidate `nnet_activation.h` templates were each instantiated with 16 FP32 values and fully partitioned input/output arrays. Each received three deterministic vectors, with all 48 output values checked. Both C simulation and XSim Verilog C/RTL co-simulation passed. The first launch failed before synthesis due to an incorrect Tcl argument and relative include path; the corrected launch used an environment variable and absolute include path. That failure was an experiment setup error, not a design failure.

| Variant | HLS estimated LUT / FF | HLS estimated clock | XSim latency / interval | Tool wall time (C sim, synthesis and co-sim) |
|---|---:|---:|---:|---:|
| Original function pipeline | 1,296 / 0 | 23.608 ns | 0 / 0 cycles, combinational report | 69.94 s |
| Candidate loop pipeline II=1 | 199 / 6 | 27.260 ns | 15 / 16 cycles | 68.53 s |

The original report says zero cycles because this unit is combinational; it does not mean zero physical delay. HLS estimated latency for the candidate was 17 cycles, so report estimates and RTL observations differ. These are synthesis estimates and limited unit simulations, not routed resource/timing, full RF model correctness, device fit, or end-to-end latency. The actual RF activation has 1,024 elements and sits in a dataflow design; the 16-element result cannot be extrapolated to its whole-model resource or timing. The full-model candidate synthesis is queued separately.

The test instantiates the copied generated `nnet_activation.h` directly:

```cpp
#include "nnet_activation.h"
struct relu_cfg : nnet::activ_config {
    static const unsigned n_in = 16;
    static const unsigned reuse_factor = 64;
};
void relu_kernel(float input[16], float output[16]) {
#pragma HLS ARRAY_PARTITION variable=input complete dim=1
#pragma HLS ARRAY_PARTITION variable=output complete dim=1
    nnet::relu<float, float, relu_cfg>(input, output);
}
```

For each sample `s = 0,1,2` and index `i = 0..15`, input is `((i*7+s*11)%31-15)*0.125f`, and output must equal `input > 0 ? input : 0`. The candidate patch is in `serial-relu-candidate.patch` in this folder. The exact original/candidate copied headers, testbench, TCL, timing, error log, and raw HLS/RTL reports remain under remote `rf/hls4ml_squarepool_fp32_20261214/relu_pipeline_unit_20261214/`. Shared-host tool time is not agent development time.
