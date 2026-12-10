# Experimental Vitis parallel Conv2D high-reuse fix

The Vitis `io_parallel` resource Conv2D kernel initialized its input index from the reuse-loop index even when the reuse factor exceeded the number of input terms. For the tested first RF convolution, 6 input terms and reuse factor 48, this read outside the input buffer and produced incorrect C simulation results. The change maps the reuse index onto input and output indices when reuse is at least the number of input terms; the existing low-reuse index progression is retained.

Validation on Vitis HLS 2024.2 and the full experimental integer RF model, with identical 220 inputs and 2,420 integer reference outputs:

- Original generated kernel, reuse 48 in five convolutions: 0/2,420 outputs matched.
- Patched kernel, reuse 48: 2,420/2,420 outputs matched; C simulation and checker 43.255 seconds.
- Patched kernel, reuse 12: 2,420/2,420 outputs matched; C simulation and checker 44.004 seconds. The first convolution has 6 input terms; later convolutions have 24, so this run exercises both index paths.

The reuse-12 case was produced by changing the ten generated convolution configuration reuse constants from 48 to 12, leaving the same generated weights and model; it is a C-simulation diagnostic and is not independently regenerated or synthesized. The generated patched template has git blob SHA `c57f4c90a5acb2e927662808af9eb4b1ea409ab3`, identical to this branch. The model uses experimental MultiThreshold and ONNX conversion fixes. This is not yet a general regression suite, RTL co-simulation, synthesis, or hardware validation. No resource or FPGA latency result is claimed. Agent development time was not independently recorded.

Related investigation and scripts: https://github.com/kimm240/hls4ml/tree/bench/rf-hls4ml-resource-investigation/benchmark-notes/rf-hls4ml-resource
