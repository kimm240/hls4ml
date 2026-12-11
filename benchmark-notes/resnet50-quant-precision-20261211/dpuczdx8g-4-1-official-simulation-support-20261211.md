# DPUCZDX8G 4.1 simulation support

AMD's [DPUCZDX8G v4.1 product guide PG338 IP facts](https://docs.amd.com/r/en-US/pg338-dpu/IP-Facts) says the supplied IP has encrypted RTL, no provided testbench or simulation model, and no supported simulation flow. It explicitly says `hw_emu` is unsupported. This applies to the documented DPUCZDX8G 4.1 product and does not rule out an independently provided proprietary simulator or other DPU variants.

This official statement is consistent with the benchmark machine's earlier minimal installed DPUCZDX8G 4.1 Vivado XSim probe, in which elaboration failed due to the encrypted IP simulation policy. The probe did not execute a ResNet-50 xmodel. Its experimental logs and scope remain in the existing DPU XSim benchmark notes.

Consequently the compiled DPU model should not be assigned a cycle-accurate latency based on this IP's ordinary Vivado/Vitis simulation flow. Actual DPU inference and end-to-end latency require a supported physical DPU platform or a separately available, documented model with validated fidelity. CPU quantizer execution, graph compilation and partition coverage are distinct evidence. No PR.
