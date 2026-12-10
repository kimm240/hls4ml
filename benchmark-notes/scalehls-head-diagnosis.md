# ScaleHLS RF head diagnosis

The combined experimental reduction and non-affine schedule fixes allow full RF model code generation, but generated native C++ did not match the validated integer reference: 0/2420 RF outputs and 0/352 synthetic outputs matched. Do not run synthesis or use the generated model for performance comparisons until correctness passes.

A separate trace compares the 8 x 128 output of the first convolution against the reference. This experiment is in progress; the mismatch location and cause have not yet been established.

The patches and tests are experimental, and small-kernel successes do not establish whole-model correctness.
