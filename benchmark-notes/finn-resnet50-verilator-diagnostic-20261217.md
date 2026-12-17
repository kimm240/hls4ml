# FINN ResNet50 Verilator diagnostic — 2026-12-17

The resumed surrogate diagnostic completed in 14,993.10 seconds wall time. During the one million pre-rising-edge samples in [10,000,000, 11,000,000), none of the 261 observed FIFO `Rdy`/`Vld` pairs changed; 13,530 of 150,528 input words were accepted and zero of 1,000 output words were produced.

At the 10M snapshot, encoded as `Rdy` then `Vld`, 14 pairs were `01` and 247 were `10`. The `01` FIFO IDs were 0–9, 11, 12, 15 and 17. These are internal FIFO signals and the values alone do not establish occupancy or identify a root cause.

The restarted run's 522 observed bits matched the previous run at each shared million-cycle snapshot from 1M through 10M. These snapshots do not establish equality between sampling points. The continuous observation establishes only that the sampled signals were inactive during the specified interval; it does not prove permanent deadlock, successful inference, hardware latency, or FPGA behavior. The simulation used a Verilator surrogate rather than the FPGA.

Remote evidence: `/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_verilator_cycle_transitions_20261217_restart/` contains `driver.cpp`, `infer.log`, `inference_time.txt`, `status.txt`, and `RESULT.md`. The earlier snapshots and FIFO index are in `../realcal_verilator_full_fifo_sample_20261216/`. The execution ended with `diagnostic_completed` and no model output; inspect FIFO topology and internal state before attributing a cause.

The observed `genSRL` RTL assigns `Rdy` to FIFO input-ready (`irdy`) and `Vld` to FIFO output-valid (`ovld`); these signals belong to opposite FIFO interfaces. Thus `01` means input-ready low and output-valid high, not a single blocked ready/valid handshake. The other FIFO interface signals and internal pointer state need separate inspection to establish the cause. Source: remote `finn/finn-rtllib/fifo/hdl/fifo.sv`, lines 177–192.
