# Fork push log

## 2026-12-09 — FINN scalar Mul → Im2Col

- Repository: https://github.com/kimm240/finn
- Branch: `fix/scalar-mul-im2col`
- Commit: `0ad1e888a16c76d9b776c21e16f1e703aa637ed8`
- Change: Adds a scalar-Mul / Im2Col reorder pass to streamlining. It handles zero padding (or no padding), rejects nonzero padding with actual padding, non-scalar/nonfinite scale, multiple consumers and graph-output intermediates; retains and re-infers tensor shape/dtype.
- Validation: 6 targeted tests and 14 combined relevant tests passed; Black 23.3.0 --check passed. On a ResNet-50 QONNX graph the transform changed INT-input MatMul/Im2Col count from 67 to 73 out of 74; one synthetic input produced bit-identical outputs (max absolute difference 0). One example is not broad numerical coverage. Full ResNet-50 still has unconverted residual/pooling operations and has not been synthesized.
- Branch existence and exact commit verified using unauthenticated `git ls-remote`. No pull request submitted.
