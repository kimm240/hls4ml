# Minimal ScaleHLS perfection + tiling reproducer

The input should produce `out[c][p] = c*255` for 8 channels and 128 positions. Tested with the experimental ScaleHLS build that also contains the reduction and QoR changes. Loop perfection materializes a single shared buffer for a pure prefix value and updates it only at the first inner position. Tiling interleaves channel and position iterations and causes a later channel's value to be read by an earlier channel. Generated C++ produced 744 incorrect values out of 1024; for instance `out[0][4]` was 765 instead of 0.

With the local `scalehls-private-opt` and `scalehls-private-translate` tools, reproduce with:

```sh
scalehls-private-opt input.mlir --scalehls-affine-loop-perfection -o perfect.mlir
scalehls-private-opt perfect.mlir '--scalehls-affine-loop-tile=tile-size=4' -o tiled.mlir
scalehls-private-translate --scalehls-emit-hlscpp tiled.mlir -o tiled.cpp
g++ -O0 -Wno-unknown-pragmas -I "$VITIS_HLS_INCLUDE" tiled.cpp testbench.cpp -o test
./test
```

The test exits nonzero for incorrect output. This is native C++ verification, not RTL. This establishes a small reproducer for the experimental build and the named pass combination; upstream behavior and a safe compiler fix still require independent verification. The full RF model may contain additional issues.
