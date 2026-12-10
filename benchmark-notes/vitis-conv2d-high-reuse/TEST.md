# Standalone C++ regression

This harness calls the generated Vitis `nnet_conv2d_resource.h` directly and compares integer outputs to a scalar dot-product reference. It tests 20 deterministic signed input/weight patterns for each of 15 valid reuse configurations over three input/output sizes; it is independent of the RF model.

A generated hls4ml Vitis project's `firmware` directory is needed because it combines Vitis and shared hls4ml headers. With Vitis HLS 2024.2 installed, run from this directory, substituting the generated project firmware path:

```sh
g++ -std=c++14 -O0 -g -fsanitize=address -Wno-unknown-pragmas \
  -I /tools/Xilinx/Vitis/2024.2/include -I /path/to/project/firmware \
  test_conv_resource_reuse.cpp -o /tmp/test_conv_resource_reuse
ASAN_OPTIONS=detect_leaks=0 /tmp/test_conv_resource_reuse
```

The generated project must contain this branch's template. In the measured run, the original template fails at input terms 6, output channels 8, reuse 12 with AddressSanitizer stack-buffer-overflow. The patched template passes all 15 configurations under AddressSanitizer in 1.136 seconds including compilation. This covers C++ behavior only, not RTL or synthesis.
