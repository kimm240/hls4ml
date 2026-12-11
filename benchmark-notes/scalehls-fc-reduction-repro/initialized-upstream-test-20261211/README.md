# Numerical check of initialized upstream loop test

This adapts the existing upstream `test/Transforms/Loop/affine-loop-perfection.mlir` by inserting a zero constant and store to initialize `%buf[0]`, which the original loads without initialization. All existing loop and arithmetic operations are otherwise retained. Inputs are deterministic and exactly representable binary fractions; `tb.cpp` calculates the expected outputs.

| Flow | Result |
|---|---|
| Buffer hoisting only, translated to native C++ | 0 / 1,024 mismatches |
| Buffer hoisting followed by baseline loop perfection | 1,024 / 1,024 mismatches; maximum absolute error 0.726562 |
| Experimental guard | rejects transformation at the inserted prefix store |

The baseline's preexisting upstream FileCheck only verifies the original test's expected IR shape; it does not check numerical semantics. This numeric check changes the upstream test to define an otherwise uninitialized read, so it is not an assertion about the original undefined execution. Its result demonstrates a bug on this initialized variant. The experimental guard rejects the inserted store; it does not provide an optimized implementation for this case. The optimizer includes an unrelated QoR change, although only standalone loop passes are invoked. This is native C++ evidence, not RTL simulation. `run.py`, `input.mlir`, `tb.cpp` and `result.json` record reproduction and timings; AMD HLS headers and the original workspace are required. No PR was sent.
