# RF ScaleHLS first-convolution offset diagnosis

The full generated RF model failed native correctness checks. On one RF input, instrumenting the first convolution output gives 576/1024 exact intermediate matches against the validated integer reference.

The generated tiled loop conditionally propagates the previous channel's threshold offset after the first tile. A manual diagnostic edit of four generated C++ assignments to use their current-channel offsets yielded 1024/1024 matches and maximum absolute error zero for that same first-layer input. This supports the offset-carry hypothesis for this case. The generated code is an experimental artifact, and this is neither a compiler patch nor proof that later layers or the full model are correct. It is native C++ execution, not RTL simulation. Additional inputs, a minimal compiler reproducer and pass-level root cause are needed.

The probe script depends on the remote benchmark workspace and previously generated reference and traced C++ artifacts. It deliberately only changes the diagnostic copy and does not authorize synthesis or performance comparison.

## Expanded native test

The paired first-layer test was expanded to 220 RF dataset inputs. Before the manual diagnostic edit, 126,720 of 225,280 intermediate values matched, and no input matched across the entire tensor. After the edit, all 225,280 values matched across all 220 inputs (maximum absolute error 0). This remains a manual change to generated code and checks only the first layer, not the compiler itself, later layers, RTL or FPGA execution. A separate full-model run is compiling.
