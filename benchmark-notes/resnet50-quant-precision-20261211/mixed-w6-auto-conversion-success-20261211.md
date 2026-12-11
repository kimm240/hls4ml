# Mixed W6 ResNet-50 FINN graph conversion

Using the same weights and calibration images, the mixed W6 internal / W8 first and last weight / A8 per-channel ResNet-50 converted to a FINN graph with 200 fpgadataflow operators plus one standard-domain input Transpose. The full conversion wrapper, including saved intermediate graphs and three CPU checks, took 389.70 s; the final hardware-operator conversion stage took 145.43 s on the shared machine. These are build-stage wall times, not agent development time or FPGA latency.

The three pre-hardware outputs matched the corresponding Brevitas top-1 indices, but no score was bit-identical and the worst of the three maximum absolute score errors was 0.108495. Earlier CPU fake quantization matched FP32 top-1 on 25/32 unlabeled COCO inputs; this is not model accuracy. Other input values, the generated hardware graph's numerical behavior, RTL simulation, synthesis and board operation have not been verified by this result.

W4 and W6 analytical resource estimates and generic-hardware CPU execution checks are queued/running, and the mismatching W4 input is being traced through earlier graphs. The models differ in quantization and neither graph-conversion result proves a physical fit. Source data, detailed timings and script: benchmark PC `resnet50_comparison/finn/quant6mixedpc_auto_spatial_conversion_20261211/`. No PR.
