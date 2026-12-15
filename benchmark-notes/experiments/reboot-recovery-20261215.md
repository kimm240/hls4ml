# Reboot recovery (2026-12-15)

The remote host booted at 14:05 local time. Earlier running processes and PID-based watchers ended; old running status files are stale and do not establish success or failure. Earlier logs and partial results are preserved. All runs below restarted from the beginning; elapsed times must not be combined with the interrupted attempts.

- SmallCloudNet full-model hls4ml synthesis: `models/smallcloudnet_beavercube/hls4ml_serial_zynq25_reboot_20261215/`, xc7z020clg400-1, 40 ns. Its first launcher exited before HLS because nounset conflicted with the tool setup; the launcher was fixed and restarted. Synthesis is running.
- EuroSAT ResNet18: `models/eurosat_resnet18/hls4ml_pool_compiler24/heldout200_precision32_reboot_20261215/` runs full-model host C simulation on the same 200 held-out images and references. It is not an RTL or FPGA result.
- ResNet50 FINN stitched Verilator: `resnet50_comparison/finn/realcal_verilator_full_inference5_reboot_20261215/` restarts inference from zero. The interrupted run reached 9 million cycles, with no model output; simulator surrogate limitations apply.
- RF: `rf/reboot_synthesis_queue_20261215/` waits for SmallCloud synthesis to finish, then runs fixed-port and unchanged-source 44-GiB synthesis retries serially, gated on available RAM and disk and source identity. A second queue attempts three-input C/RTL co-simulation only when each synthesis succeeds. Scripts passed shell syntax checks; queue transitions and results remain unverified.

These are ongoing attempts, not completed synthesis, accuracy, latency or hardware measurements. Other interrupted jobs and their former queues still need recovery or explicit disposition.
