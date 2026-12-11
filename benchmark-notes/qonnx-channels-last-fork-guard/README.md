# QONNX channels-last conversion: transpose fork

Candidate fix against QONNX commit 4c1f9b4452bb90e743f3bd7e182603fa5096af06. The adjacent patch contains the source change and a regression test; it is stored here because a writable QONNX fork was not available. This branch is an hls4ml fork, not a QONNX pull request.

A transpose feeding both Sigmoid and Mul in a SiLU subgraph was moved past only one consumer. The transformation reused the tensor name, causing an incompatible Mul shape. The change refuses this move when the transpose has multiple successor nodes; later fork-handling passes may duplicate the transpose.

Regression test: fails on the unmodified QONNX source with ONNX Runtime incompatible Mul dimensions; passes with the guard. An extracted first YOLOv5n Conv–Sigmoid–Mul from the benchmark model was converted and executed on one real COCO image: 1,638,400 output values matched ONNX Runtime with rtol=1e-4 and atol=1e-4, max absolute difference 2.0176172256469727e-05.

The unmodified full YOLO raw-head graph conversion returned exit code 0 after 1,815.88 s, but its first Mul could not execute because of this shape error. A full conversion with the candidate guard and subsequent three-head output verification are running. Neither full-model correctness nor hls4ml synthesis is established yet. The hls4ml configuration parser independently failed on empty node names; that remains to be resolved and tested.
