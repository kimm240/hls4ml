# SmallCloudNet experimental serial memory architecture

This branch records a project-specific experiment built from hls4ml-generated
SmallCloudNet firmware. It is not an upstream hls4ml implementation or a
general ONNX compiler. Scripts use absolute paths from the original remote PC;
generated projects, input fixtures, model weights and toolchain are not
committed. The original generated design, fixed-point types and inputs are
documented in the parent branch.

Changes under investigation: serial convolution using original fixed-point
product/accumulation order, top-level AXI memory instead of parallel ports,
channel-first compaction of repeated post-normalization constants, and a
separate variant with loop-scoped transpose/ReLU/pooling pipelining. All
851,968 scale and bias entries were checked for exact repeated channel
blocks, reducing their storage representation to 2,560 values. This is not a
measurement of FPGA resource reduction.

The serial and serial-plus-constant-compaction projects each matched all
recorded prior C-simulation logit values on one synthetic input, after using
the existing checked convolution-buffer compaction. Recorded text equality
is not an internal bitwise guarantee or dataset-level verification. The looped variant also matches the recorded baseline on one synthetic input;
full-model synthesis remains queued.

The standalone 64x1024 channel affine stage uses the model's actual first
scale and bias and synthetic test inputs. C simulation and Verilog XSim
co-simulation matched all 65,536 outputs; the single RTL transaction took
73,812 cycles. HLS synthesis estimated 65,556 cycles, 2,086 LUT, 1,989 FF,
1 DSP and 6 BRAM18. Target: xczu7ev-ffvc1156-2-e, 10 ns. These numbers are
for one AXI-wrapped operation, not whole-model latency, post-route resources,
or board timing. One transaction gives no throughput interval. More detailed
logs and all private/local fixtures are on the remote workstation.
