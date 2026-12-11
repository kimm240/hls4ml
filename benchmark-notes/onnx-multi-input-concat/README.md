# Variadic ONNX Concat

The YOLOv5n raw-head graph contains a four-input Concat, while hls4ml Concatenate accepts two inputs. This branch, based on the separate unnamed-node fix, lowers only variadic ONNX Concat into ordered binary Concatenate stages. It preserves the original final output and rejects concatenation along the batch axis. Intermediate names avoid graph tensor and layer name collisions.

Two actual HLS C simulations of a four-input model, with varied input lengths and axes 1 and -1, matched ONNX Runtime; fixed<24,12> precision and exactly representable test inputs were used. Additional tests cover generated-name collisions, batch-axis rejection, and preserving the input ONNX model. Four new tests plus two unnamed-node tests passed using the exact published parser, and two existing ONNX convolution-name tests passed against the local combined worktree.

A parser-only probe of the earlier YOLO graph progressed past its four-input Concat and next failed at an empty optional operator input. That graph independently has a QONNX layout error, so the probe is not end-to-end correctness evidence. A fixed QONNX graph conversion and numerical verification remain in progress; full YOLO HLS synthesis, resource utilization, and latency are not established.
