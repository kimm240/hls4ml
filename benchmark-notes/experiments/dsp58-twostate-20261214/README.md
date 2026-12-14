# Experimental DSP58 two-state simulation probe

Verilator whole-network lint reported unsupported tristate handling inside connections to AMD's DSP58 simulation primitive. This experiment generates a **local, experimental** copy of the Vivado 2024.2 unisim DSP58 model with comparisons against Z replaced under the assumption that inputs are 0 or 1. This removes the original model's Z behavior and cannot validate unknown or high-impedance inputs. Do not use it as a hardware model until assumptions are independently established and validation is sufficient.

A side-by-side XSim check compared the generated copy against the original `unisims_ver.DSP58` using the single default parameter configuration in `tb.sv`, fixed operation control, deterministic varying data, reset and clock-enable stalls. It passed 1,024 cycles, with 973 known P outputs after warm-up, comparing P, PCOUT and CARRYOUT. This checks one configuration only; it does not cover all DSP modes, X/Z semantics, the corresponding DSP48E2 changes, or a whole neural network. It is not a resource or latency result.

The vendor source is not redistributed. Reproduce with Vivado 2024.2:

```sh
source "$VIVADO_ROOT/settings64.sh"
python3 make_probe.py "$VIVADO_ROOT/data/verilog/src/unisims/DSP58.v" DSP58_probe.v
xvlog --sv DSP58_probe.v tb.sv "$VIVADO_ROOT/data/verilog/src/glbl.v"
xelab tb glbl -L unisims_ver -s dsp_probe
xsim dsp_probe --runall
```

Expected marker for this specific probe: `TEST_PASS cycles=1024 known=973 changes=874`. Logs and full-design lint trials are on the experiment machine under `/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/`. The separate full-network XSim run has not completed.

## Whole-design preflight

A FINN ResNet-50 stitched-partition Verilator lint completed with exit code 0 in 166.901 seconds using the floating-point surrogate and experimental locally transformed DSP58 and DSP48E2 device models. This was lint only: it does not demonstrate that a simulator compiles, runs, matches XSim, or yields valid latency. The actual network configurations have not yet been validated; X/Z behavior is deliberately not preserved. A separate simulator-build and idle-clock smoke test was launched afterward.

## DSP48E2 and output activity

A matching default-configuration DSP48E2 test passed 1,024 cycles with 973 known P outputs and 874 output changes; the DSP58 test was strengthened to require activity and obtained the same counts. Both tests compare P, PCOUT and CARRYOUT. They exercise fixed controls and only one parameter configuration per primitive; they do not establish correctness for the full network or X/Z inputs.

For DSP48E2, run the commands above with `make_dsp48e2_probe.py`, input `$VIVADO_ROOT/data/verilog/src/unisims/DSP48E2.v`, output `DSP48E2_probe.v`, and testbench `tb_dsp48e2.sv`. The expected marker is `TEST_PASS cycles=1024 known=973 changes=874`.

## FINN-inspired parameter subset

`tb_dsp58_finnparam.sv` and `tb_dsp48e2_finnparam.sv` additionally exercise configurations including `AMULTSEL=AD`, `AREG=1`, `BREG=2`, and a registered pre-adder, inspired by FINN's MVAU implementation. Each passed 1,024 cycles with 973 known outputs and 869 output changes. Run the same commands as above, choosing the appropriate FINN-inspired testbench. These are not a complete replica of every instantiated parameter, control trace or X/Z case in the network, so they do not establish full-design equivalence.
