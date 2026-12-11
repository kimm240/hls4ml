# Unnamed ONNX nodes: hls4ml parser

ONNX node names are optional. The hls4ml ONNX parser previously indexed the first character of an empty node name and failed with IndexError; QONNX channels-last conversion produced unnamed Transpose nodes in the YOLOv5n raw-head graph.

This branch gives unnamed nodes deterministic collision-avoiding names on a deep copy only when needed. The supplied regression tests check output-layer naming, collisions, and preservation of the caller's model. Both tests failed on the previous parser and passed with the patch. The two existing ONNX convolution-name tests also passed in the local worktree. The two new tests additionally passed with the exact parser content on this branch.

A probe on the original converted YOLO graph progressed beyond unnamed nodes, then stopped at a four-input Concat that hls4ml does not currently parse. That graph has an independently identified QONNX shape error, so this is a parser capability probe, not a correctness or synthesis result. A separately fixed QONNX full-graph conversion and numerical verification are in progress; the parser will be retried only after that verification passes. Agent coding time was not independently measured.
