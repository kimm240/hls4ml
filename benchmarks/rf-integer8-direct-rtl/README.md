# Direct RTL for the FINN integer RF model

This is an agent-written, model-specific sequential RTL implementation of the
same quantized graph, weights and thresholds as the RF FINN experiment. It
has a custom local input-write/output-read interface, not AXI or FINN's
streaming interface. Input transfer and output read cycles are outside the
reported computation interval. An on-board system, clock routing, data
movement and CPU preprocessing are not implemented here.

Behavioral XSim 2024.2 passed 220 held-out RF signals, all 2,420 final integer
outputs matching a native C++ reference independently checked against QONNX
on those same 220 inputs. An earlier five-input RTL check compared directly
with QONNX and all 55 outputs matched. The testbench counted 198,656 cycles
per inference between starting compute and done, excluding 256 input writes
and output reads. Results cover 220 signals and are not exhaustive or a
full hardware verification. Vivado OOC route completed; see
four_way_comparison.md for utilization and clocking limits. No board timing is established.

From the development marker 2026-12-10T01:48:42Z to the five-input XSim PASS
at 01:51:09Z was 147 seconds elapsed. This is not independent fresh-agent
time: the same agent already knew the model architecture and had a prepared
quantized ONNX graph, fixtures, C++ reference and working environment. It
excludes prior model preparation and synthesis/route. Initial XSim elaboration
failed because the RTL lacked a timescale; this was corrected and rerun.

The model-specific ROM files and RF test inputs are deliberately not included.
`prepare_rtl.py` generates them from the local graph and fixtures and contains
workstation-specific paths; the branch is not portable without those assets.
Do not treat an OOC result as CPU/FPGA end-to-end performance.
