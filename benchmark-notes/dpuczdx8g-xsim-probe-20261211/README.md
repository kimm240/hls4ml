# DPUCZDX8G XSim availability probe

2026-12-11, experiment PC, Vivado/XSim 2024.2. The installed ZCU104 2024.2 base platform includes `hw_emu/hw_emu.xsa`. The locally available DPUCZDX8G v4.1 TRD is documented for Vitis 2022.2, so version compatibility has not been established. An xmodel and an emulation-capable platform alone do not prove a complete executable DPU simulation.

The DPU TRD IP has protected source and its access policy denies decryption when activity is simulation. A direct parser/elaboration probe, using only installed tools and unmodified IP, produced:

| Command | Wall time | Result |
| --- | ---: | --- |
| `xvlog -sv .../DPUCZDX8G_v4_1_0_vl_dpu.sv` | 1.22 s | exit 0 **with critical warning** Common 17-1378: decryption policy forbids reading content |
| `xvlog -sv .../DPUCZDX8G_v4_1_0_vl_top.sv` | 1.18 s | exit 0 with same critical warning |
| `xelab work.DPUCZDX8G_v4_1_0 -s dpu_probe` | 1.03 s | exit 1, XSIM 43-3225: cannot find design unit |

A zero parser exit is therefore not a successful DPU simulation. This is a deliberately minimal isolated probe: it does not rule out a separately supplied authorized simulation model or a complete version-matched packaged hardware-emulation flow. No xmodel was run and no DPU cycles or latency were obtained. The encrypted source was not altered.

Reproduce in a new empty directory, replacing `$IP` with the local DPU IP directory:

```sh
/tools/Xilinx/Vivado/2024.2/bin/xvlog -sv "$IP/hdl/DPUCZDX8G_v4_1_0_vl_dpu.sv"
/tools/Xilinx/Vivado/2024.2/bin/xvlog -sv "$IP/hdl/DPUCZDX8G_v4_1_0_vl_top.sv"
/tools/Xilinx/Vivado/2024.2/bin/xelab work.DPUCZDX8G_v4_1_0 -s dpu_probe
```

Top source SHA-256: `20e1c3f5fc5ce48f48cb1486e255ca07b97c281d1306056b0556885b97a38dad`; IP component metadata SHA-256: `0211da6d9cda21fc3ff19c8f1d8c7dbc780a37078023981c37a023cd4b55f3c3`. The TRD IP files and local probe logs are not redistributed here.

AMD describes DPU compilation to XO and subsequent platform linking in the [DPU product guide](https://docs.amd.com/r/en-US/pg338-dpu/Customizing-and-Generating-the-Core-in-the-Vitis-IDE); the [embedded development guide](https://docs.amd.com/r/2024.2-English/ug1701-vitis-accelerated-embedded/Running-the-System-on-Embedded-Processor-Platform) describes XRT hardware emulation generically. Neither demonstrates that this particular protected IP package supplies a working simulation model.
