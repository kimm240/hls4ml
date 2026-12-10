# ResNet-50 hls4ml exploratory diagnostics

Uses torchvision `ResNet50_Weights.IMAGENET1K_V2` exported to ONNX. The local
model and image fixtures are not included. The scripts contain absolute paths
from the remote workstation and require model data, hls4ml, vendor tools, and
the experimental converter fixes; this is not a portable one-command repro.
HLS tests use manually compacted convolution buffer code and selected typedef
changes; they are diagnostic projects, not clean automatic compilation.

On one synthetic input, the repaired full graph contains 53/53 convolutions.
The partial fixed<24,12> C simulation predicted class 21, matching FP32, with
maximum absolute logit error 0.5764. On one exploratory CloudSEN12+ satellite
patch resized and ImageNet-normalized, FP32 predicted class 293 while the same
HLS project predicted class 80; max logit error was 2.0871. This satellite
input is out of distribution for ImageNet and is a functional stress input,
not an accuracy benchmark. A separate fixed<32,12> diagnostic is running.
No whole-model RTL, FPGA resources, board inference or fresh-agent development
time is established by these runs. CPU C-simulation wall time is not FPGA
latency. The QONNX/FINN and Vitis AI attempts remain separately documented.
