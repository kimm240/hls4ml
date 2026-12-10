# Experimental QONNX MultiThreshold extension

This is a research prototype for the Vitis `io_parallel` backend, not a general QONNX frontend or upstream support claim. It builds on this branch's inputless-precision changes. Call `register()` from `multithreshold_extension.py` before converting a model. The registered source is copied into the generated HLS firmware.

Supported subset: static batch-one channels-first tensors; constant sorted finite integer thresholds, signed 32-bit representable, shared or one row per channel; integer bias, unit output scale, INT8 or UINT8 output range. Threshold storage must be signed integer of at least 32 bits and output storage signed integer of at least 9 bits. Unsupported types, scale, ranges, layout and streaming are rejected. Other model layers and layout transforms must also be supported by hls4ml. This prototype does not validate model accuracy or guarantee that a design fits or meets timing.

Run from the repository root with the required ONNX, NumPy, pytest and hls4ml dependencies, plus a Vitis HLS environment for native compilation:

```sh
python -m pytest -q examples/onnx_multithreshold/test_multithreshold.py
```

RF experiment: the same integer QONNX model and weights used for FINN were converted after a numerically checked channels-last rewrite of its convolution nodes. Five convolution and nine MultiThreshold calls were generated. Native Vitis HLS C simulation matched 2,420 of 2,420 QONNX reference outputs for 220 supplied RF input vectors. This is functional C simulation, not dataset accuracy or RTL validation. The generated firmware from the version with added precision guards is byte-for-byte identical to that used in this test. Full-model synthesis and RTL co-simulation are separate work, with results to be recorded only when complete.
