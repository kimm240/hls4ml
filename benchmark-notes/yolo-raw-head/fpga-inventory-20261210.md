# Remote FPGA inventory (2026-12-10)

Vivado 2024.2 Hardware Manager read-only enumeration found one Digilent JTAG target with `arm_dap` and `xc7z020` devices. No configuration or programming was performed. USB also listed a Digilent-compatible FTDI interface; enumeration alone does not prove the exact board model, installed operating system, runtime, or usable network path.

The YOLO DPU graph in this experiment was compiled for ZCU104 `xczu7ev`, a different device family and part from the detected `xc7z020`. Do not claim that the compiled ZCU104 DPU can run directly on the detected board. Neither a matching DPU image nor device-level YOLO execution has been established here. `fpga-readonly-inventory.tcl` records the enumeration method; the local log includes the target's hardware identifier and remains on the remote PC.
