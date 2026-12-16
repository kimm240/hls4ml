# FINN cycle-transition diagnostic: first snapshot

2026-12-16 20:46 KST. The transition-instrumented surrogate-IP Verilator run reached 1,000,000 cycles: input 3270/150528, output 0/1000, reported loop wall 1977.833 s. The earlier surrogate-IP run at the same cycle reported input 3270/150528, output 0/1000, loop wall 1039.626 s. All 522 ready/valid bits (261 pairs) in the two snapshots match exactly. The new raw snapshot is in cycle_transition_1000000.log; the original run is resnet50_comparison/finn/realcal_verilator_full_fifo_sample_20261216/infer.log on the remote host.

This checks only one sampled state and counters; it does not prove identical behavior at every cycle. The new run continues to observe transitions between cycles 10,000,000 and 11,000,000, so its transition counts and full-inference result are not yet available. Surrogate IP and simulator wall time do not measure actual FPGA hardware.
