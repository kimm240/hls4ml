# Experimental floating-point IP simulation surrogate

This is an **experimental simulation model**, not a synthesizable replacement or a validated full-model result. It calls the AMD Vitis 2024.2 floating-point bit-accurate C model using DPI and implements only the 32-bit add, multiply and signed fixed-to-float configurations exercised here. The simulator and AMD library/IP files must be supplied by the user.

## Evidence

Three generated Vivado 2024.2 floating-point IP wrappers were compared side by side with `surrogate.sv` in XSim. The testbench ran 2,048 cycles with independent A/B valid patterns, clock-enable stalls, special values and pseudorandom inputs; valid signals and valid outputs matched after the initial pipeline warm-up. The candidate uses the vendor C model for numerical results. This is three representative wrappers, not proof for all possible data or configurations, not a full-network result, not a timing estimate and not board execution.

The original generated vendor wrappers and vendor C model are not included. On the experiment machine they are `add.v`, `mul.v`, and `conv.v` in `/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/fp_ip_surrogate_independent_valid_20261214/`; this same directory holds the test and logs. They correspond to the module names in `tb.sv`; compatible IP must be generated in Vivado to reproduce elsewhere.

## Local reproduction (with licensed AMD tools installed)

1. Put these three files and the matching generated IP wrappers in a working directory.
2. Source Vivado 2024.2 `settings64.sh`. Set `FPO_LIB` to the Vitis `lnx64/tools/fpo_v7_1` directory, then add it and Vivado's `lib/lnx64.o` to `LD_LIBRARY_PATH`.
3. Build: `g++ -shared -fPIC -O2 -I "$VITIS_ROOT/include" cmodel.cpp -L "$FPO_LIB" -Wl,-rpath,"$FPO_LIB" -lIp_floating_point_v7_1_bitacc_cmodel -o libcmodel_probe.so`.
4. Compile and run: `xvlog --sv add.v mul.v conv.v surrogate.sv tb.sv`; `xelab --timescale 1ns/1ps --sv_lib ./libcmodel_probe tb -L floating_point_v7_1_19 -L unisims_ver -s fp_probe`; `xsim fp_probe --runall`. Check for `TEST_PASS cycles=2048`.

The full ResNet stitched design additionally uses device primitives. Verilator preflight and XSim whole-network execution are separate, unfinished experiments; passing this test must not be used to claim equivalence or latency for that design.

## Full-design preflight status

The first whole-design Verilator lint attempt exposed a missing AMD `glbl` reference. An experimental wrapper including the official `glbl.v` and wiring the actual top-level ports resolved that particular issue, but the next lint attempt failed with `Unsupported: tristate in top-level IO` at connections to an AMD DSP primitive. This is a simulator/device-library compatibility failure; it is not a successful full-model simulation and no performance result follows from it. The original XSim run remains active separately.
