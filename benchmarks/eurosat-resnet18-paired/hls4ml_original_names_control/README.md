# Original ONNX names with patched hls4ml converter

The original ONNX graph, including digit-leading names, was converted using
the same locally modified hls4ml names worktree as the safe-name retry
(commit dd1e0a1). No model-name normalization was applied. The generated code
contains 20 convolution calls, compared with 12 from the earlier conversion
using a different hls4ml installation. Conversion exited successfully and
took 57.08 seconds on the shared host. This control shows that manual model
renaming is not necessary for this conversion with that patched converter.

The local patch maps sanitized graph input and initializer names to node input
references. An earlier installation sanitized initializer declarations but
left node references unchanged. The two focused patch tests passed on this
run (2 passed in 4.21 s): a small named Conv was compiled and evaluated,
and a sanitized-name collision was rejected. This evidence supports the
converter wiring explanation for this case, but the full EuroSAT C output,
complete regression suite and hardware behavior are not yet verified.

Both original- and safe-name retries use different hls4ml code and Python
environments from the initial failed conversion. This is not a one-line-only
controlled patch comparison; see the dedicated small-convolution patch tests
in the names worktree and their baseline results. The model, data and local
dependencies are not bundled.
