# W6/A7 versus W6/A8 FINN analytical estimates

Same ResNet-50 checkpoint and calibration images, W6 internal weights, W8 first/final weights, default FINN folding and xczu7ev-ffvc1156-2-e target. The activation precision differs and the models do not produce identical predictions.

| FINN default analytical estimate | W6/A8 | W6/A7 |
| --- | ---: | ---: |
| Total BRAM18 | 20,072 | 16,296 |
| Of which thresholding BRAM18 | 7,521 | 3,745 |
| LUT | 88,315 | 79,403 |
| DSP | 21 | 21 |
| Estimated critical-path cycles | 3,758,317,705 | 3,758,317,705 |

The estimated BRAM decrease is 3,776 BRAM18, or 18.81%, entirely from the reported thresholding node group. The target device has 624 BRAM18, so both default-folding estimates remain far above that figure. These are analytical, pre-synthesis estimates, not measurements of physical memory, placement, timing closure, device latency or power. The CPU input transpose and system integration are outside this cost accounting. Different folding, memory design and estimator errors may change results.

The A7 variant was selected using the same small unlabeled 32-image FP32 top-1 agreement screen; it tied A8 at 25/32 but predicted a different class on 2/32 images. This is not an independent task-accuracy result. The converted A7 generic FINN hardware graph's 32-input CPU equivalence test is queued, not completed.

Script, report hashes and summary: benchmark PC `resnet50_comparison/finn/quant_activation_best_finn_20261211/compare_a8.py` and `compare_a8.json`. No PR.
