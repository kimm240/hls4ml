# Reject unlowered ONNX convolution at HLS writing

ONNX Conv is an intermediate node that should be lowered to Conv1D/Conv2D
(or a supported alternative) before Vivado/Vitis HLS code generation. If it
remains, this writer previously emitted no function for it and could emit
downstream consumers of an unwritten output. This branch fails early with
the offending layer names rather than generating a misleading project.

Focused tests: the Vivado and Vitis writers reject a fake unlowered node;
a real minimal ONNX name-wiring reproducer is rejected before source creation;
a successfully lowered ONNX convolution still writes successfully. Four
tests passed. On clean base d0ffbba, the real reproducer fails the expected
exception check because the writer does not raise. Both runs used the same
Python environment and a test-local Constant compatibility workaround.

This is a diagnostic, not a fix for the underlying ONNX name wiring or
support for dynamic weights. It applies to the Vivado writer's single-model
path (including Vitis inheritance); multi-graph and other backend writers
are not covered. It does not validate full-model accuracy, all unsupported
node types, or the complete test suite. AI-assisted; pending human review.

The focused test and existing ONNX activation/multi-output regressions passed
12/12 in 43.55 seconds, with eight warnings, using the same isolated Python
3.12 plus FINN site-packages for PyTorch. This is not the complete suite.
The captured clean-base reproducer still does not raise, as expected.
