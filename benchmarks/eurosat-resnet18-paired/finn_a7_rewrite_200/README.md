# Seven-bit EuroSAT graph rewrite: 200-image CPU validation

The 7-bit ReLU model's CPU QONNX outputs were compared before and after the
fork/scalar rewrite for the same 200 held-out images. Top-1 agreed for
199/200; the before graph and fake-quant each got 187 correct, while the
rewritten graph got 188. Maximum absolute logit difference over all samples
was 0.08547 and mean absolute difference was 0.006575.

The changed example is subset index 166, row ID 2217, label 2. Top-1 changed
from 6 to 2; its before-rewrite top-two margin was 0.03352 and its maximum
absolute logit change was 0.01868. This explains why the class was sensitive
to a small score change but does not establish the numerical root cause.

This is not exact numerical equivalence and must not be reported as 200/200
matching. It is CPU graph execution, not RTL, FPGA inference or accuracy of
a placed device. The separate pooling rewrite check on these samples is
running. Script and workspace dependencies are in the adjacent
finn_a7_conversion directory; model and dataset are not bundled.

For the differing sample, moving the linear operation past the fork alone
left the logits unchanged. Applying the subsequent Streamline pass group
changed its top-1 from 6 to 2 and changed logits by up to 0.01868; the
following Im2Col pass group caused no further change in this sample.
This isolates the effect to a group, not an individual transformation or
numerical root cause. A finer pass-by-pass CPU diagnostic is running; its
first launch had a missing explicit import, corrected in the included
script, and the failure log is retained.

Pass-by-pass CPU isolation found the first top-1 change during
MoveScalarMulPastMatMul: immediately after that transformation, before its
normal cleanup steps, the predicted class changed from 6 to 2 and maximum
logit difference from the fork-only baseline was 0.018681. The cleanup did
not change that result. This isolates a transformation invocation for one
sample; the invocation may rewrite multiple nodes, and numerical root cause,
generality, and hardware implications remain unproven.

The separate pool rewrite check completed for all 200 images: top-1 agreed
200/200, both graphs classified 188 correctly, max absolute logit difference
was 2.861e-6. This comparison starts after the earlier scalar rewrite and
does not remove its 199/200 discrepancy.

Eleven eligible scalar moves were tested one at a time on the same pre-pass
graph and the disagreeing image. Moving Mul_13 across MatMul_10 alone changed
the prediction from 6 to 2, with max output difference 0.018681; this
identifies an independently sufficient move for the observed image. It does
not establish the cause, all-input behavior or hardware correctness.

## One observed threshold crossing

With only Mul_13 moved across MatMul_10, the first changed downstream
MultiThreshold output contains one changed element (channel 171). Its input
was 1284.5047607421875 before and 1284.505126953125 after the move; the
nearest threshold is 1284.5050048828125, between those values. The quantized
output changes from 16 to 17 and differences propagate through subsequent
layers. This is direct CPU evidence of a threshold crossing in the one
disagreeing image. It does not determine the correct mathematical result,
prove an upstream bug, validate all samples or establish FPGA behavior.

The single affected MatMul element was independently recomputed with a
float64 dot product from the same float32 vector, weights and scale. The
result was 1284.5050907582045, above the threshold 1284.5050048828125.
The original float32 execution was below and the moved float32 execution
above; for this one element the moved value is closer to this higher-precision
reference. This does not settle the expected behavior: preserving the original
FP32 program output and approximating real arithmetic are different criteria,
and FP64 is not an FPGA result. A single-node exclusion trial is running to
investigate whether original behavior can be retained while lowering.

A selective-skip experiment based only on the transient node name did not
preserve the original output (top-1 remained 2). A second attempt keyed by
an initializer name also did not preserve it. Node/tensor names can be
regenerated as passes run, so neither attempt establishes that the intended
move was actually skipped. A third trial identifies the MatMul using its
weight contents and records intermediate matches; it is still running. None
of these attempts establishes hardware compatibility.

A content-keyed exclusion tracks the target MatMul by its initializer values
rather than transient names. On the disagreeing image, the resulting
pre-pooling graph has the same top-1 and logits as the baseline (max absolute
difference 0). This is one sample only. A follow-on pool rewrite and hardware
lowering with the same exclusion is running; hardware compatibility and
200-sample agreement are unproven.

The content-keyed skip was carried through the pool rewrite and compared
against the original graph on indices 0, 79, 159, 166; top-1 agreed on all
four and the previously discrepant index 166 had max absolute logit
difference 9.54e-7. The target MatMul retained FLOAT32 input. FINN
step_convert_to_hw failed with non-contiguous dataflow because the MatMul
remained unconverted. Thus this particular skip does not produce a complete
FINN hardware-operator graph. The script's EXIT=0 only means its exception
was recorded; status is failed. A 200-sample CPU evaluation of the pre-pool
skip graph is running. This is not a tested end-to-end solution.
