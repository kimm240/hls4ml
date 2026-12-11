# YOLO verified-graph generation queue

These are experiment-specific scripts captured from the remote benchmark, not a general hls4ml API. They assume the project directory structure, paths and a particular queue PID in the script; adjust these to reproduce on another host or after a restart. The separate timed_stage.py wrapper and fixed QONNX graph are required.

The queue waits for the QONNX three-raw-head numerical comparison and hls4ml configuration parsing to succeed, then waits for at least 24 GiB MemAvailable. It launches model graph generation with a 6 GiB virtual-memory limit and records wall and child CPU time. The graph is the YOLOv5n backbone plus three detection convolution heads; CPU decode/NMS are excluded. The candidate uses Vitis backend io_stream, requested reuse factor 4096 and fixed<16,6>; it is an unverified implementation configuration, not an accuracy or speed claim.

The queue has been installed and is waiting on preceding work. No HLS graph-generation success, RTL, synthesis, resource, or latency result is asserted. Validation currently consists of one real image's raw heads; even if that passes it is not dataset-level accuracy. A previous probe on a QONNX graph with known shape errors failed during HLS graph construction and must not be treated as a valid full-model result.
