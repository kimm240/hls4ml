# Allo Conv2D coordinate precision: reproduced and candidate fix

At Allo commit `cd4522690c49caea31ca34b6e1776768470902bb`, the [Conv2D library](https://github.com/cornell-zhang/allo/blob/cd4522690c49caea31ca34b6e1776768470902bb/allo/library/nn.py#L271-L289) uses tensor type `Ty` for spatial coordinates. This can round coordinates when the tensor type is FP16.

An actual Allo LLVM run of a 1x1, stride-1, unpadded convolution of width 2051 demonstrated the issue: output position 2049 should be 2.0, but returned 1.0 from position 2048. The corresponding FP32 control matched every output. The independent `fp16_index_hypothesis.py` remains a numerical explanation and is not the compiler test.

The experimental [conv2d-index.patch](conv2d-index.patch) changes the two spatial coordinate declarations to Allo's `index` type and adds four regression tests. With the candidate, FP16 and FP32 cases with padding 0 and 1 matched their NumPy references elementwise, including position 2049; candidate pytest passed 4/4. In a separate baseline pytest run the two FP16 cases failed while two FP32 passed, but the immediate baseline failure was an LLVM JIT missing `__floattihf` symbol. Therefore this pytest run itself does not prove numerical mismatch; the separate completed Allo probe above does.

The candidate also compiled an existing FP32 RF square-pool model through Allo LLVM and generated HLS C++. Across 220 RF inputs top-1 matched PyTorch 220/220, max logit error `5.24521e-6`. This is an FP32 rewrite, not the matched integer board implementation. There is no C/RTL co-simulation, FPGA synthesis, area, latency or hardware proof for this patch. This does not establish that the width-128 RF model was affected by the original issue.

Apply against the base commit with `git apply conv2d-index.patch`; patch SHA-256 `a24eaa95f55df1e9fd96d1601f131d4ae24a34ba39e880ac9c542240db3e97ae`. The patch is stored in this hls4ml benchmark fork because an Allo fork is not connected; it is not an hls4ml change or an upstream PR.

The written task specification-to-focused-verification interval was 154.21 s; it includes waiting and excludes earlier investigation. This agent had prior context, so it is not a fresh independent-agent development time. Host was shared with other experiments.

Raw remote artifacts: `engines/allo-fp16-index-probe-20261214/result.json`, `engines/allo-index-fix-task-20261214/{result.json,pytest.log,pytest_baseline.log,verification.json,events.jsonl}`, and `engines/allo-index-fix-rf-20261214/result.json`. Before upstream contribution, extend shapes, strides, dilation, input types and backend coverage, verify the backend's index-width behavior and execute synthesis/RTL tests.

## Native generated C++ and FPGA HLS validation in progress

The original and fixed generic FP16 convolution C++ were each emitted by Allo and compiled with the Vitis floating-point model library. On 2,051 test outputs, the original produced one mismatch at position 2049 while the fixed version passed all values. Separate average-pool and max-pool generated C++ showed the same one baseline mismatch and all-pass results with their respective fixes. These are native C++ executions, not RTL or board results.

Six matching HLS projects were prepared for xc7z020 at a requested 40 ns (convolution, average pool and max pool, each baseline and fixed). A guarded sequential job runs C simulation and synthesis for each, followed by fixed-version C/RTL co-simulation where synthesis succeeds. Baseline C simulation is expected to fail the functional test; this is tracked explicitly, not treated as a pass. No result from this HLS job is yet claimed. Remote artifacts: `engines/allo-index-rtl-validation-20261214/`.

The first Vitis HLS cases have now run on xc7z020 at requested 40 ns. Original convolution C simulation failed with exactly one mismatch at index 2049 (1.0 versus expected 2.0); its standalone HLS synthesis nevertheless completed in 56.42 s with pre-route estimates 780 LUT, 619 FF, 4 DSP and 0 BRAM18. The fixed convolution C simulation passed all 2,051 outputs; its synthesis is still running. Baseline resources describe a functionally wrong design and do not establish FPGA performance. The fixed design's RTL simulation and resources remain pending.

## Fixed Conv2D RTL co-simulation

The candidate's full 2051-output FP16 convolution C/RTL co-simulation passed on xc7z020 using Vitis HLS 2024.2/XSim; all 2051 values matched, and one transaction took 2054 reported RTL cycles. The requested clock was 40 ns; no place/route or board timing has been performed. The cosimulation command took 62.60 s on a shared host.

| Candidate | C sim | HLS estimated latency | HLS estimate LUT / FF / DSP / BRAM18 | HLS synthesis wall |
|---|---|---:|---|---:|
| Baseline | fails one value | 2059 cycles | 780 / 619 / 4 / 0 | 56.42 s |
| Index fix | passes 2051 values; RTL co-sim passes | 2056 cycles | 279 / 368 / 4 / 0 | 51.07 s |

These are pre-route HLS estimates for one synthetic 1x1 kernel, exclude surrounding memory/interface infrastructure and are not full AI-model results. Baseline computes an incorrect result, so these numbers are not a fair comparison of two correct implementations. HLS estimated cycles and RTL co-simulation cycles are distinct measurements. The AMD ROSS synthesis-report parser was also tried on staged report copies, but could not recognize this version's report marker; the numbers above were read from the completed original `conv2d_csynth.rpt` and `conv2d_cosim.rpt` directly.

## Signed and unsigned 8-bit LLVM probe

In a separate synthetic 1x1 convolution of width 260, Allo LLVM baseline output mismatched at all three nonzero positions 130, 200 and 256 for signed INT8, and at position 256 for UINT8. With the Conv2D index candidate, both types matched all 260 reference outputs. These particular weights and values avoid arithmetic overflow. This is a focused CPU compiler test, not RTL or model accuracy. Pooling was probed separately; max pooling also exhibited an independent initialization issue documented on branch `bench/allo-maxpool-init-fix`. Raw artifacts: `engines/allo-int8-index-probe-20261214/{baseline,convfix,poolfix}.json`.
