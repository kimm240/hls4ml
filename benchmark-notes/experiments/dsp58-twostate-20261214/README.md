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

Expected marker for this specific probe: `TEST_PASS cycles=1024 known=973`. Logs and full-design lint trials are on the experiment machine under `/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/`. The separate full-network XSim run has not completed.
