# Experimental opt-in static transpose code generation

The Vitis/Vivado transpose template now accepts `StaticTranspose: true` in an individual transpose's LayerName or LayerType configuration for `io_parallel`. By default the existing generic implementation is retained. The optional implementation emits constant indexed assignments for positive static shapes and valid axis permutations, bounded to 65,536 elements; an explicit request with `io_stream` or an invalid option value fails. This is experimental and not enabled automatically.

Validation:

- Nine pytest cases passed, covering all axis permutations of three different shapes, invalid shapes/permutations, size bound, the default, opt-in, non-boolean input and the `io_stream` rejection.
- A small ONNX transpose was generated and executed with the option absent and with the option enabled: both matched NumPy on 24 elements; 5.372 s wall time included generating, compiling and executing both.
- A whole experimental RF graph using the option for nine transpose nodes produced exact results for 220 inputs / 2,420 outputs in Vitis HLS C simulation. Generation plus C simulation and checking took 47.117 s.
- The full RF test used separate existing ONNX initializer/precision fixes and an experimental MultiThreshold extension; this code branch alone does not provide those dependencies. HLS synthesis, general RTL co-simulation, and complete upstream test suite have not passed yet. No general speedup or timing closure is claimed. Agent development time was not recorded.

The earlier generated-project experiment and in-progress HLS design-size snapshots are documented in [the separate benchmark branch](https://github.com/kimm240/hls4ml/tree/bench/rf-static-transpose-codegen/benchmark-notes/rf-static-transpose). Local-tested source blob `f7f0df9981916269107f79f70e1f3c7a87e4ad52` matches this branch.
