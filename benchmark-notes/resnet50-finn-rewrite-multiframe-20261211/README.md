# ResNet-50 FINN graph rewrite: three real-input checks

The previously produced 8-bit streamlined QONNX graph and its fork-rewritten graph use the same model weights. Two example photos and one exploratory satellite ROI were resized directly to 224×224 and normalized with ImageNet mean/std; the satellite ROI was rounded to uint8 first. On each input, all 1,000 output scores matched bit-for-bit between the two quantized graphs.

| Input | FP32 ONNX top-1 index | 8-bit QONNX top-1 index | Rewrite score equality |
|---|---:|---:|---:|
| bus.jpg | 654 | 111 | 1,000 / 1,000 |
| zidane.jpg | 834 | 111 | 1,000 / 1,000 |
| satellite ROI | 80 | 111 | 1,000 / 1,000 |

All three quantized top-1 predictions differ from FP32; this is a warning that rewrite equivalence does not solve the existing quantization-quality issue. There are no ground-truth labels for this check, preprocessing is exploratory, and the satellite image is out-of-domain for ImageNet. Three examples do not establish accuracy or general semantic equivalence. The QONNX runs are CPU execution, not FINN FPGA inference; the full ResNet-50 FINN build is still incomplete. Source/model/input hashes and measured host run times are in the JSON files; these times are not FPGA latency. No PR was sent.
