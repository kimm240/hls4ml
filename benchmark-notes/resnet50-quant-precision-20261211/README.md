# ResNet-50 lower-bit quantization: matched-input CPU study

All three attempts start from the same pretrained checkpoint, use the same 32 calibration images and the same disjoint 32 held-out images (hashes checked). They run Brevitas host fake-quantization. The images lack ImageNet labels, so this measures agreement with the FP32 model, not classification accuracy.

| Weight / activation precision | FP32 top-1 agreement | Distinct predicted classes | Maximum logit error vs FP32 |
| --- | ---: | ---: | ---: |
| 8 / 8 | 25/32 | 30 | 2.2571 |
| 4 / 8 | 0/32 | 4 | 20.1354 |
| 4 / 4 | 0/32 | 3 | 20.7180 |

The two naive 4-bit-weight post-training configurations concentrated predictions in a few classes. This does not establish that 4-bit weights are inherently unusable: calibration choices, per-channel quantization, retraining or other configurations have not been evaluated. It does establish that these particular configurations fail to preserve FP32 top-1 on this sample. The weights and calibration inputs were matched, but quantization precision differs.

Both 4-bit variants successfully exported QONNX on retry. The first W4A4 attempt completed CPU evaluation but failed QONNX export because `onnxoptimizer` was absent; the package was linked from an existing environment and the retry completed. The first launch also had a shell quoting error in its available-memory guard, causing it to run without that initial guard; the retry used corrected memory and swap checks. The failure snapshot is preserved in `w4a4_failed_export.json`.

W4A4 FINN graph conversion was attempted as a **feasibility and diagnostic experiment despite its poor numerical agreement**. A mixed version keeping the first and final weights at 8 bits, internal weights at 4 bits, and activations at 8 bits has since completed. None of these numbers are FPGA resource use, FPGA latency, or post-route timing. Source inputs, model files and full individual run outputs remain on the experiment PC; the summary includes their hashes and per-image predictions.

A per-output-channel W4/A8 variant has also been evaluated. A small standalone Brevitas instantiation verified that its selected weight quantizer reports 4 bits and a separate scale for each output channel. This is only a quantizer configuration check; this small check does not establish its ResNet-50 behavior or FPGA feasibility. See `w4perchannel_a8.py` and its launcher.

## W4A4 hardware conversion failure and retry

The W4A4 QONNX graph passed earlier rewrite stages, but FINN hardware conversion failed because `ReduceMean`, `Reshape` and `MatMul` remained inside a non-contiguous dataflow partition. The relevant `ReduceMean` takes an NCHW rank-4 tensor, reduces axes -1 and -2, and keeps dimensions; this is the spatial global mean. The prior successful W8 graph instead had `GlobalAveragePool`, which existing FINN transformations recognize. The W4 `ReduceMean` is preceded by a scalar multiplication, so moving the scalar after the pool is also necessary to obtain an integer pool input.

An experimental retry replaces this one explicitly verified node with `GlobalAveragePool`, checks three CPU outputs before/after replacement, applies existing scalar reorder and global-accumulator lowering, and attempts hardware conversion. It is running or waiting for resources as of the snapshot; output equivalence and hardware conversion are not yet established. The earlier complete failure is `w4a4_finn_conversion_result.json`; retry script is `w4a4_reducemean_gap_retry.py`. Even successful conversion would not remedy the W4 model's poor FP32 agreement or prove FPGA synthesis.

## Further matched-input results

The mixed W8-first-and-last/W4-internal/A8 model agreed with FP32 top-1 on 0/32 inputs and produced only three distinct predicted classes. Per-output-channel W4/A8 agreed on 5/32, with 25 distinct predicted classes. Both QONNX exports completed. These are unlabeled CPU fake-quant results, not an accuracy measurement or a hardware conversion result. A combined mixed/per-channel variant subsequently completed. See `compare_extended.json` and `mixed_perchannel.py`.

The specific W4 `ReduceMean` rewrite retry converted it to `GlobalAveragePool`; on three inputs that change retained the same top-1 with maximum output score difference at most 6.68e-6. One `GlobalAccPool` was then inferred. Subsequent output checks and hardware-op conversion completed.

The three subsequent CPU comparisons after global-accumulator lowering also retained top-1, with max score difference at most 3.82e-6 relative to the pre-rewrite W4 graph. The W4 hardware conversion completed. A partition/specialization and analytical-estimate script has been queued after that conversion and the mixed-precision evaluation; its launcher explicitly skips estimation if conversion did not succeed. It remains a feasibility check for a numerically poor configuration, not evidence that the model fits or meets accuracy.

## Completed W4 conversion and analytical comparison

The rewritten W4 graph completed FINN hardware-op conversion (202 nodes) and partition/specialization (one CPU input Transpose and a 201-node dataflow partition). The default-folding analytical estimates for W4A4 versus W8A8 are 6,766 versus 20,071 BRAM18 and 51,868 versus 88,732 LUT. An HLS target report lists 624 BRAM18 on the target. These are incomplete analytical estimates, not placed design utilization; the W4 numerical agreement remains 0/32. See `w4_vs_w8_estimate.md` for the same-target settings and all limits.

The first/final W8, internal W4, per-channel variant achieved 6/32 FP32 top-1 agreement on the same unlabeled inputs, versus 5/32 for all-W4 per-channel and 25/32 for W8A8. This does not measure accuracy or prove 4-bit model quality.

## Mixed/per-channel FINN rewrite check

The mixed/per-channel QONNX conversion reached the hardware-op stage. On the three initially checked inputs, rewritten and original Brevitas graphs retained the same top-1 but none of the 1,000 scores were bit-identical in any case; the largest observed score difference was 0.29871. Only three inputs were checked, and hardware conversion was still running at this snapshot. A 32-input CPU rewrite comparison is queued after conversion and the W6 trial. See `mixedpc_conversion_running_snapshot.json` and `mixedpc_rewrite_eval32.py`. This is distinct from FP32 model accuracy and FPGA execution.
