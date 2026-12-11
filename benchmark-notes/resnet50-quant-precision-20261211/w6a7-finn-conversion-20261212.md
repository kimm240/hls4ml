# W6/A7 ResNet-50 FINN graph conversion

The candidate selected from the 32-image exploratory activation sweep (internal per-channel W6, W8 first/final layer weights, A7 activations) passed FINN hardware-operator graph conversion, producing 201 nodes. Hardware-operator conversion took 156.26 s; the wrapper including other graph stages and three CPU checks took 403.10 s on the shared host. These are compilation-phase times, not agent development or hardware latency.

For three inputs, the pre-hardware converted graph retained the Brevitas model's top-1 predictions, while none of the 1,000 scores was bit-identical on any sample; the largest observed absolute score difference was 0.18942. Three cases cannot establish numerical equivalence. The preliminary Brevitas CPU fake-quant top-1 agreement with FP32 was 25/32 unlabeled COCO images; no labeled accuracy is reported.

The default-folding analytical estimate is in progress and will be compared with W6/A8 when complete. Graph conversion alone does not prove synthesized RTL, physical fit, measured latency, timing closure or FPGA functionality. Records: benchmark PC `resnet50_comparison/finn/quant_activation_best_finn_20261211/`. No PR.
