# Input reshape width microprobe

Two small Vitis HLS 2024.2 kernels target xc7z020clg400-1 at 40 ns and use the same `ap_vld`, 256-element, complete-array-reshape input pattern seen in the full RF design. They sum the same input vector, containing each integer from -128 through 127, into a signed 16-bit result. These are isolated test kernels, not the RF model.

| Probe | HLS C sim | HLS synthesis | Generated Verilog input | Width warning | RTL cosim |
|---|---|---|---|---|---|
| 256 × INT32 | pass | pass | 8,192 bits | HLS 214-292: exceeds 8,191 | not run |
| 256 × INT8 | pass | pass | 2,048 bits | same warning absent | pass, one vector/one summed output |

The INT32 tool warning says a port *might* be shrunk or cosimulation fail; in this microprobe its generated Verilog declares `input [8191:0] x`, so a shrunk port or functional error was **not** demonstrated. INT8 declared `input [2047:0] x` and passed its one-vector C/RTL cosimulation. Because the output is a single sum, this does not prove all individual input elements are correctly mapped, and neither probe establishes full-model results.

On a loaded host the INT32 C-sim-plus-synthesis command took 21.543 s; INT8 C-sim-plus-synthesis-plus-RTL-cosim took 43.985 s. The commands do different work, so these are not a fair performance comparison, FPGA latency or agent development times. The full RF INT8 C simulation passed separately; its synthesis is queued and must be checked independently.

**Follow-up:** a separate INT8 identity microkernel subsequently passed C/RTL cosimulation with two opposite-order vectors and 512/512 element comparisons. This strengthens evidence for the isolated reshaped interface, not the full RF model; see `int8-identity/README.md`.
