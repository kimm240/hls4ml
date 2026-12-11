# RF ResNet: experimental narrower accumulators

This experiment configures the INT8 input and static transpose RF model with
19-bit signed convolution accumulators and results, and a 25-bit signed
dense accumulator and result. The widths were motivated by conservative
interval bounds computed for a separate integer reference with the same
weights; those bounds alone do not prove intermediate equivalence in hls4ml.

| Stage | Outcome | Wall time on shared host |
|---|---|---:|
| Initial generation | failed: configured post-lowering layer name was absent | 0.391 s |
| Generation retry | failed: wrong editable hls4ml checkout, inputless precision pass | 0.387 s |
| Generation with named ONNX layers and static-transpose checkout | complete | 0.526 s |
| HLS C simulation, 220 existing RF inputs | 2,420/2,420 scores match integer reference | 21.558 s |
| HLS C simulation, 32 synthetic INT8 inputs including -128 and 127 | 352/352 scores match | 14.797 s |

These are command wall times, not independent agent development time.
The design has not yet passed full-model RTL simulation, HLS synthesis,
place and route, or physical execution. Its FPGA latency and resources
are unknown. The synthesis is queued behind existing workloads, subject to
memory availability. No claim is made that all possible input cases are
equivalent or that narrower precision reduces resource use.

The [generation script](generate_resource.py) uses the existing local
project files and experimental MultiThreshold extension. It requires the
local ONNX model, weights and Python environment, which are not included.
It also explicitly requires the `static-transpose-codegen` hls4ml
worktree via `PYTHONPATH`; the default editable install was a different
checkout and caused the second failure.
