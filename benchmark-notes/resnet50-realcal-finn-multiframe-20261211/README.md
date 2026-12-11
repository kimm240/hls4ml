# Calibrated ResNet-50 QONNX rewrite on three inputs

This graph uses the earlier 8-bit model calibrated with 16 augmentations of bus.jpg. Its original and fork-plus-Streamline rewritten QONNX outputs were run on the same two example photos and a satellite ROI.

| Input | FP32 top-1 | Calibrated top-1 | Rewritten top-1 | Max score difference, original vs rewritten |
|---|---:|---:|---:|---:|
| bus.jpg | 654 | 654 | 654 | 0.106645 |
| zidane.jpg | 834 | 834 | 834 | 0.072931 |
| satellite ROI | 80 | 80 | 80 | 0.059994 |

All 1,000 score elements differ in each of the three cases. Fork-plus-Streamline reduced MatMul/Im2Col float inputs from 24 to 7 of 74 but is **not bit-exact** on this calibrated graph. Stage isolation on zidane and the satellite ROI found exact equality for all 1,000 scores after MoveLinearPastFork alone; the subsequent Streamline pipeline changed all 1,000 scores. These observations do not identify which Streamline subpass caused the difference; see `stages_result.json`. Bus was used for calibration; the satellite input is out-of-domain. Three examples do not establish accuracy or general equivalence. This is QONNX CPU execution, not FPGA inference; FINN full-model conversion remains incomplete. Inputs and source-model hashes, code and host timings are in `result.json`; model/data are not bundled. No PR was sent.

A further one-input trace found exact output equality after each of the first ten Streamline transforms; output first differed after `MoveScalarMulPastMatMul` and its cleanup transforms (max absolute difference 0.0729315). This identifies a stage, not yet a root cause. See `run_streamline_trace.py` and `streamline_trace_result.json`. Omitting this transform in the complete Streamline sequence produced bit-identical outputs for all 1,000 scores on each of three inputs. However, only 50 of 74 MatMul/Im2Col inputs were integer (24 float32), the same as before the rewrite; the ordinary rewrite produced 67 integer and 7 float32 inputs. Thus omission recovers observed equivalence at the cost of losing the desired datatype improvement. Transform time was 31.39 s; CPU execution was 5.89–6.72 s per case, not FPGA latency. See `run_skip_scalar.py` and `skip_scalar_result.json`. This is an experimental workaround, not proof of general correctness or a completed hardware conversion.

Intermediate tracing on zidane identified 17 reorder candidates. At the first changed `MultiThreshold`, its input differed by at most 2.2888e-5 and 5 of 802,816 output values differed by one quantization step; later thresholds had more changed values. This supports quantization-boundary amplification in this observed execution but does not prove a universal root cause. See `run_threshold_trace.py` and `threshold_trace_result.json`. A targeted experiment leaving the first two candidate operations in place while reordering the rest is running; it is not a validated compiler fix.
