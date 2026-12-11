# Mixed-W4 one-input class score margin

For the single input where the original mixed-W4 Brevitas model and the converted FINN graph chose different top-1 classes, CPU score inspection found:

| Stage | class 706 logit | class 791 logit | top-1 |
| --- | ---: | ---: | ---: |
| Brevitas | 8.495559 | 8.492384 | 706 |
| Exported QONNX | 8.488811 | 8.491522 | 791 |
| FINN rewritten graph | 8.498268 | 8.520518 | 791 |

Brevitas's top-two margin is about 0.00317, and the two classes swap after export. All three stages have the same unordered top-five classes on this image. The QONNX model differs from Brevitas by up to 0.1993 over all 1,000 output logits, so this finding does not establish the source of those numerical differences or establish general correctness. One-image analysis, no ground-truth label or RTL execution. Full layer-level tracing is queued.

Scripts and source output: benchmark PC `resnet50_comparison/finn/quant4mixedpc_score_margin_20261211/`; image hash `876902644e2ed8bb4c9d0286096a265b427aafbf365d715995f5e41b6a75c106`. No PR.
