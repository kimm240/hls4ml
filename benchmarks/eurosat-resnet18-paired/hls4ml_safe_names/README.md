# Digit-leading ONNX value names: EuroSAT conversion retry

The previous conversion emitted 12 convolution calls for a 20-convolution
graph and read eight convolution result arrays without a producer. In that
particular graph the missing weights all had digit-leading value names. This
retry prefixes all digit-leading graph value names consistently across node
edges, initializers and value-info, with a collision check, before conversion.

The regenerated HLS C++ now contains 20 convolution calls; the original output
contains 12. The QONNX CPU check compares the original channels-last model
with the renamed/decomposed model for indices 0, 79 and 159, with maximum
absolute differences below 1.5e-6, and each agrees with the FP32 reference
top-1. Conversion took 58.38 seconds on a loaded host. These are structural
and ONNX-level checks, not a successful HLS model simulation or hardware
validation. A new C simulation has been queued for the same three samples
after the existing memory-intensive compiler completes.

This is a model-input name workaround, not a tested general hls4ml patch.
Converter source root cause and behavior for collisions and other names remain
to be investigated. The script depends on the original workspace, ONNX model,
dataset, local hls4ml worktree and Python environment; weights/model binaries
are not bundled. The first environment attempt failed due to missing hls4ml;
the recorded successful retry used hls4ml-isolated-py312.

## Control needed for attribution

The successful retry used the local hls4ml names worktree, which differs
from the installation used for the original generated project. Its existing
experimental patch maps sanitized initializer names to node inputs. Therefore
both model names and converter version changed, and the 12-versus-20 result
cannot attribute causation to the ONNX rename alone. A control conversion of
the original, unrenamed graph using the same patched worktree is running.

The included parser audit, run against the current patched worktree, shows that
the original graph's digit-leading weights map to sanitized Constant names
and match parser layer names. This is parser-level evidence only, not yet the
result of the control code generation or numerical execution.

The queued full-model simulation initially exited before compiling because
the AMD settings script reads an unset variable under shell nounset. The
launcher now disables nounset around the settings script and waits for the
already-started ResNet-50 compilation before proceeding. The error is retained
in csim_watcher_env_failure.log. No corrected-model C-simulation result is
available yet.
