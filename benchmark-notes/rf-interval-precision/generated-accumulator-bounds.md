# Bounds using generated HLS constants

The [checker](check_generated_accumulator_bounds.py) reads the generated
hls4ml weight files, zero biases, threshold configuration and accumulator
typedefs. Under the documented graph-edge and Resource-kernel indexing
assumptions, independently bounded activations give these conservative
ranges for signed INT8 model input:

| Operation | Conservative accumulator range | Minimum signed bits | Configured bits |
|---|---:|---:|---:|
| First convolution | -62,263 .. 62,177 | 17 | 19 |
| Residual conv 1 | -148,665 .. 91,800 | 19 | 19 |
| Residual conv 2 | -52,020 .. 104,040 | 18 | 19 |
| Residual conv 3 | -136,680 .. 141,780 | 19 | 19 |
| Residual conv 4 | -111,690 .. 158,100 | 19 | 19 |
| Dense before separately added output bias | -8,682,240 .. 5,255,040 | 25 | 25 |

Each product interval includes zero, so the bounds also cover partial
accumulations under those assumptions. The script checks selected type and
threshold configuration fields and records source hashes. It does not derive
all graph edges or prove kernel semantics from C++; it relies on the separately
checked indexing and threshold-range assumptions. This is not an RTL proof or
a resource/latency measurement. Full-model HLS C simulation matched 4,400
board inputs; full-model RTL and synthesis are pending.
