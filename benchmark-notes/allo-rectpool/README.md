# Allo rectangular AvgPool2d experimental patch

This archive is stored in the user's hls4ml benchmark fork because no Allo fork is available through the connected account. It is a patch for Allo, not an hls4ml source change. No PR was opened.

Base Allo commit `cd4522690c49caea31ca34b6e1776768470902bb`; patch SHA-256 `a41f1a72692e338af892589aab452430043b33997ac406c7f125c9de001aca10`.

```sh
git checkout cd4522690c49caea31ca34b6e1776768470902bb
git apply /path/to/rectpool.patch
# With Allo's compatible LLVM bindings, activate its conda environment first.
python -m pytest -q tests/pytorch/test_avgpool2d_rect.py
```

The candidate adds rectangular zero-padding-free NCHW pooling with independent kernel and stride, registers its Allo schedule, and rejects unsupported ceil/divisor or padding modes instead of silently returning a wrong result. Existing scalar square padded handling is retained. It is not claimed to cover every PyTorch AvgPool2d option.

On the experiment host, the candidate source files were overlaid onto an Allo build of the same base commit. Eight focused tests passed, including RF-shaped 1x128 pooling, rectangular overlapping pooling, existing square cases and rejection cases. The full related FP32 Conv2D RF model (same learned weights with Conv1D represented as Conv2D) ran through Allo LLVM: 220/220 top-1 agreements with its PyTorch reference, maximum absolute difference `6.67572e-6` across 2420 scores. HLS C++ generation succeeded, SHA-256 `1f44b65b4e5c1f974bfe9c3f688d4c8ad3881d667c3375f34b1c335e70ab5b60`; generated C++ and CPU LLVM results do not establish HLS synthesis, RTL behavior, FPGA timing or resource use.

The first test attempt failed three cases because the new kernel schedule was not registered; after adding registration all eight passed. The recorded task interval from its written specification through verification was 931.83 seconds, including queue and idle time, after the agent had already investigated the failure. It is not a fresh independently assigned agent's total development time. Focused test wrappers were 4.10 s failed, 4.59 s passed; complete RF wrapper was 10.13 s on a shared host, including container start.

Separately, Allo's square-pool/expanded-dense model passed Vitis HLS C simulation for 33 scores over three inputs at absolute tolerance 1e-4; this is a different generated code path from the rectangle patch. Its HLS synthesis is underway. Neither model is bit-identical to the integer FPGA RF implementation. Remote evidence: `engines/allo-rectpool-task-20261212/{verification.json,result.json,events.jsonl,focused_tests_retry.log}`, `engines/allo-rf-squarepool-hls-20261212/`.

A separate self-checking native C++ test was then prepared from the rectangular-pooling generated code itself: 3 RF inputs / 33 scores passed at absolute tolerance 1e-4 against the corresponding PyTorch outputs. This validates native compilation/execution for those cases, not HLS or RTL. Its Vitis HLS C simulation and synthesis are queued for the same xc7z020 part and 40 ns target used by the square-pool experiment. Remote artifacts: `engines/allo-rf-rectpool-hls-20261212/`.

Both square-pool and rectangular-pool versions now have three-input Vitis HLS C/RTL co-simulation jobs queued after their respective successful synthesis. Each testbench compares all 33 values against its PyTorch reference; a missing synthesis or missing explicit pass evidence prevents a pass verdict. Neither co-simulation has run yet. The currently active square-pool synthesis emitted an initiation-interval warning about limited ports for an array; no final schedule, latency or resource report is available yet.
