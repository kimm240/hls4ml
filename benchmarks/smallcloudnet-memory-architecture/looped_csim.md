
## SmallCloudNet loop-pipelined memory architecture C simulation

The serial-convolution, compact-broadcast, AXI-memory variant with transpose,
ReLU and pooling loop-scope pipeline modifications completed host C simulation
on one synthetic image. Its recorded text logits match the earlier generated
baseline exactly, and 1024/1024 class pixels match CPU FP32; max absolute
CPU logit error is 0.283498. This is not a bitwise internal-state comparison,
an RTL test, or dataset-wide correctness evidence. A separate real-image
comparison using the serial + compact-broadcast project is running.

A gated whole-model HLS synthesis is queued: it requires the looped C-sim
comparison to complete and match the recorded baseline, the original parallel
synthesis to finish, and at least 24 GiB of available system memory. It has
not yet launched; inspect serial_looped_synth_queue_20261210.json. This avoids
running two potentially large whole-model synthesis jobs concurrently.
The standalone 64x1024 channel-affine stage was independently co-simulated:
65,536 outputs matched and one Verilog transaction took 73,812 cycles; an
implementation attempt is running. Operator results do not imply whole-model
resource fit or FPGA timing closure.
