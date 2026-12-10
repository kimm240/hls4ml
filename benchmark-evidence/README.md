# Baseline comparison for ONNX initializer-name tests

On 2026-12-09 the two tests in test/pytest/test_onnx_conv_names.py passed
on this worktree (dd1e0a1, isolated Python 3.12 environment): 2 passed in
4.21 seconds. The first compiles and runs a small generated convolution;
the second checks rejection of sanitized name collisions.

The same test file was run in a separate directory against the existing
/home/user/onnx-hls4ml-study/.venv installed hls4ml (Python 3.10). With no
workaround the name-wiring test first hits a separate inputless-Constant
IndexError; the collision test does not raise. With the script-local Constant
compatibility workaround used for the earlier EuroSAT conversion, the
name-wiring test reaches conversion but fails the assertion that a Conv2D was
formed, and the collision test still does not raise (2 failed). The two
environments and potentially library versions differ, so this is evidence of
a reproduced failure and fix behavior, not a perfectly controlled single
commit comparison. Neither this test nor the worktree full-model conversion
proves EuroSAT accuracy or RTL correctness.

## Same-environment clean-source control

Using the same Python 3.12 environment, the same test file and the same
script-local Constant compatibility workaround, a detached clean checkout at
d0ffbba failed both tests (2 failed, 0.12 s). The patched checkout at c29c9bc
passed both (2 passed, 3.78 s), including generated C++ execution. This
controls the Python environment and the compatibility workaround for these
two tests; the patches still need broader regression and full-model testing.

An initial comparison mistakenly used the main worktree at d0ffbba but its
source tree had uncommitted changes, including the name-wiring modification.
That run passed the wiring test and failed only the collision test; it is
preserved as base_same_env.log but must not be treated as the clean baseline.

## Additional ONNX regressions

On the patched worktree, name-wiring plus ONNX activation tests passed
8/8 (27.21 s). The multi-output ONNX tests passed 2/2 (17.38 s) with eight
warnings, using the isolated Python 3.12 environment plus the FINN Python
3.12 site-packages on PYTHONPATH to provide CPU PyTorch. This mixed
dependency environment differs from the first test run; exact commands and
logs are included. These are focused generated-C++ tests, not a complete
hls4ml test suite or FPGA synthesis.

An initial combined run failed collection because PyTorch was missing from
the isolated environment; that failure is retained as well.
