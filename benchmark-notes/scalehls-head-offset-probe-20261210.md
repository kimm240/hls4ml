# RF ScaleHLS first-convolution offset diagnosis

The full generated RF model failed native correctness checks. On one RF input, instrumenting the first convolution output gives 576/1024 exact intermediate matches against the validated integer reference.

The generated tiled loop conditionally propagates the previous channel's threshold offset after the first tile. A manual diagnostic edit of four generated C++ assignments to use their current-channel offsets yielded 1024/1024 matches and maximum absolute error zero for that same first-layer input. This supports the offset-carry hypothesis for this case. The generated code is an experimental artifact, and this is neither a compiler patch nor proof that later layers or the full model are correct. It is native C++ execution, not RTL simulation. Additional inputs, a minimal compiler reproducer and pass-level root cause are needed.

The probe script depends on the remote benchmark workspace and previously generated reference and traced C++ artifacts. It deliberately only changes the diagnostic copy and does not authorize synthesis or performance comparison.
