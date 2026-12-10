# FINN 7-bit ReLU model conversion

The 7-bit ReLU Brevitas EuroSAT model (8-bit input and per-channel weights)
had 187/200 correct on CPU fake-quant, versus 190/200 FP32, without
retraining. The initial ZCU104 FINN estimate build took 100.8 seconds and
reported builder_status=-1 during phase_convert_to_hardware: Im2Col and
MatMul operators were not converted to a contiguous streaming partition.
The surrounding shell exited zero because the Python script records FINN's
return status in JSON rather than returning it; do not interpret EXIT=0
as build success.

The corresponding 8-bit model previously required graph rewrites for this
case. The same existing rewrite is running for 7-bit, including a
three-sample before/after CPU comparison. No successful rewrite, complete
hardware conversion, RTL simulation or FPGA result is claimed yet.

The model and data are not bundled; scripts reference the existing benchmark
workspace and FINN environment. See build_dataflow.log for error details.

The first rewrite launch failed immediately because the active FINN source
did not include the custom Im2Col pass. The launcher was updated to put the
existing finn-im2col-worktree source on PYTHONPATH; this is a locally modified
FINN branch, not stock FINN. The retry is running. The initial error log is
retained.

The patched graph rewrite completed in 50.19 seconds: integer input
MatMul/Im2Col nodes increased from 18/41 to 40/41. On the same three test
images, before/after top-1 agreed in all cases; maximum absolute logit
differences were 0, 0.03326, and 0.04028. This is CPU QONNX evidence only.

The follow-on pool/hardware launcher initially failed due to nounset interacting
with AMD settings scripts; it was fixed and restarted, with the error log
retained. Pool conversion and FINN hardware lowering remain unverified.

The 7-bit pool rewrite passed three CPU before/after top-1 checks; maximum
logit differences were below 1.5e-6. The follow-on hardware script had a
path substitution error and processed the 8-bit pool graph instead, overwriting
the generated 8-bit pool_rewritten_hw/converted.onnx and its status JSON.
The previous bytes were not backed up; equivalence with the overwritten
artifact has not been established. Existing runs had already read their input
graph before this mistake; their recorded outputs are preserved. The wrong
conversion result is not treated as 7-bit evidence. The script path was
corrected, and a separate 7-bit hardware conversion retry is running.

The corrected 7-bit hardware-operator conversion completed in 37.82 seconds
and produced 115 nodes with the same operator counts as the current 8-bit
converted graph (one outer Transpose and hardware operators including 21
MVAUs). This is lowering into FINN operators, not RTL simulation or full
FPGA implementation. Three-sample CPU checks apply to the pre-hardware
rewrite. The low-PE estimate build now runs with the same target and folding
configuration as the 8-bit trial; its output remains pending.

The overwritten 8-bit converted graph has the same operator-type counts as
the 7-bit graph, but this comparison does not establish byte-for-byte or
functional equivalence to its own earlier overwritten 8-bit version.

A separate CPU validation of graph rewriting on all 200 held-out images was
started. It compares the pre-rewrite and rewritten graphs against existing
7-bit fake-quant logits and checks row IDs. If that completes, a subsequent
pool-rewrite validation uses the recorded rewrite outputs and same examples.
These jobs are pending; no 200-image result is asserted yet.
