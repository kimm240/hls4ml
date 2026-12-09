# FINN RadioML VGG10 on ZCU104: preliminary result

The upstream quantized RadioML VGG10 example is from https://github.com/Xilinx/finn-examples/tree/main/build/vgg10-radioml; model download uses its official script. The original network has 3D inputs; QONNX Change3DTo4DTensors was applied for this FINN build. Input is 1x2x1024x1. Target is xczu7ev-ffvc1156-2-e, 10 ns, FINN and Vivado/Vitis HLS 2024.2; folding defaults are explicit and differ from the upstream optimized configuration.

- Final stitched IP XSI performance simulation: 1,655,970 cycles for one frame; 16.5597 ms at 100 MHz. No steady-state FPS, no routed timing proof, no CPU/AXI transfer.
- One deterministic synthetic RF-shaped input was checked end-to-end against the QONNX model. The RTL returned the same single class. This is not logits equivalence, real RF dataset accuracy, or exhaustive verification. Preprocessing execution emitted warnings about rounding INT4 annotated activations.
- Full FINN build elapsed 1656.47s on a busy remote x86 host. This is build time, not agent development time. No clean independent specification-to-verified-code time was recorded.
- Full stitched Vivado out-of-context synthesis is running. Resource totals and post-route results are not yet available; included Tcl uses the original machine's absolute paths and must be adapted when reproducing.

The model checkpoint, build outputs, synthetic input arrays and simulator artifacts are not committed. See prepare_rtlsim_fixture.py for the seed and verify_fixture.json for input/output shape. JSON reports contain raw measured data. A source or test success for this model does not imply comparison with EuroSAT, ImageNet ResNet-50, or other methods.
