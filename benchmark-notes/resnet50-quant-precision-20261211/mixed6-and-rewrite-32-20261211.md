# ResNet-50 mixed precision and conversion retry

Same checkpoint, 32 COCO calibration images and a disjoint 32 COCO128 images without ImageNet labels. Both are CPU results: agreement is not accuracy, model execution speed, or FPGA speed. Direct resizing is exploratory and differs from typical ImageNet validation preprocessing.

| Variant | FP32 top-1 agreement | Scope |
| --- | ---: | --- |
| Brevitas per-channel W4 internal, W8 first/last, A8 | 6/32 | CPU fake quantization |
| Brevitas per-channel W6 internal, W8 first/last, A8 | 25/32 | CPU fake quantization |
| FINN-rewritten mixed-W4 graph | 6/32 | CPU QONNX |

The mixed-W4 rewritten graph agreed with the original mixed-W4 Brevitas top-1 on 31/32 inputs, but no frame had all 1000 scores bit-identical; maximum score error over the 32 inputs was 0.3141501. Input 000000000073.jpg was the sole top-1 mismatch (Brevitas 706, rewritten 791). These are not labeled accuracy measurements. Rewrites and quantization need diagnosis before claiming correctness.

The original mixed-W4 hardware graph conversion failed after 190.08 seconds because spatial ReduceMean remained between streaming layers, together with unconverted Reshape/MatMul. The overall previous conversion wrapper elapsed 458.43 seconds under concurrent host load, including CPU checks. A separate full pipeline retry with the new conservative spatial mean pass plus the prior multithreshold bias fix started at 14:18:44 UTC; mixed-W6 is queued after it, followed by a stage-by-stage trace of the mismatching input. Their results are pending. These times are build-stage times, not agent development time, FPGA latency, or independent clean-machine benchmarks. Neither this note nor successful graph conversion proves synthesized, placed/routed, or functioning FPGA hardware.

Inputs, per-image results, scripts and running status on benchmark PC: `resnet50_comparison/finn/quant6mixedpc_coco32cal_20261211/`, `quant4mixedpc_rewrite_eval32_20261211/`, `quant4mixedpc_auto_spatial_conversion_20261211/`, `quant6mixedpc_auto_spatial_conversion_20261211/`, and `quant4mixedpc_mismatch_trace_20261211/`.
