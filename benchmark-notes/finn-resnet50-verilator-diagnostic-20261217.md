# FINN ResNet50 Verilator diagnostic — 2026-12-17

The resumed surrogate diagnostic completed in 14,993.10 seconds wall time. During the one million pre-rising-edge samples in [10,000,000, 11,000,000), none of the 261 observed ready/valid pairs changed; 13,530 of 150,528 input words were accepted and zero of 1,000 output words were produced.

The restarted run's 522 observed ready/valid bits matched the previous run at each shared million-cycle snapshot from 1M through 10M. These snapshots do not establish equality between sampling points. The continuous observation establishes only that the sampled handshakes were inactive during the specified interval; it does not prove permanent deadlock, successful inference, hardware latency, or FPGA behavior. The simulation used a Verilator surrogate rather than the FPGA.

Remote evidence: `/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_verilator_cycle_transitions_20261217_restart/` contains `driver.cpp`, `infer.log`, `inference_time.txt`, `status.txt`, and `RESULT.md`. The earlier snapshots are in `../realcal_verilator_full_fifo_sample_20261216/infer.log`. The execution ended with `diagnostic_completed` and no model output; investigate FIFO topology and internal state before attributing a cause.
