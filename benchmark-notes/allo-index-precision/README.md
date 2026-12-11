# Allo convolution coordinate precision: hypothesis, not a confirmed compiler bug

At Allo commit `cd4522690c49caea31ca34b6e1776768470902bb`, [the Conv2D library](https://github.com/cornell-zhang/allo/blob/cd4522690c49caea31ca34b6e1776768470902bb/allo/library/nn.py#L271-L289) declares spatial coordinates using the input data type `Ty`. The earlier generated FP32 RF HLS C++ also contains conversion of coordinates to float and then to an integer for indexing. This source observation does not establish an HLS area, cycle or correctness impact.

Potential case to test: if the selected Allo lowering actually converts a width coordinate to IEEE binary16 before converting it to an index, 2049 rounds to 2048. In a width-2051 1x1 convolution this could select the wrong element. Run `python3 fp16_index_hypothesis.py` for a standalone demonstration of the numerical premise using Python's binary16 encoding.

**This is not an execution of Allo, its MLIR lowering, C++, RTL or PyTorch.** It does not establish that a particular Allo backend supports FP16 for this kernel or performs these casts. It does not establish that the RF model, whose width is 128, is affected. Further work after the experiment PC returns:

1. Compile a specific FP16 1x1 convolution with input width 2051, compare every output to PyTorch and inspect emitted MLIR/C++ coordinate types.
2. Repeat for representative narrow integer/fixed types and both padded and unpadded cases; distinguish arithmetic rounding from index wrapping.
3. If an actual mismatch is confirmed, try an index-typed coordinate, test negative padding coordinates and existing Conv2D behavior, and compare actual HLS reports only after successful synthesis.

Do not interpret the existing HLS memory-port warning as caused by these conversions: that warning identified a separate output-array access conflict, and synthesis had not completed when the remote host became unreachable. No code change, upstream PR, or verified performance claim is made.
