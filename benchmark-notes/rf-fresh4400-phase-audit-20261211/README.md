# RF board phase audit

All 35 recorded batches per design are checked for contiguous offsets, 4,400 total samples, 48,400 compared outputs and no recorded mismatches. The saved check files are hashed in order in result.json. This is a re-analysis of existing physical Arty Z7 runs, not a new board run.

| Path | CPU input cycles, median | Poll/compute cycles, median | CPU output cycles, median | Total, nominal ms |
| --- | ---: | ---: | ---: | ---: |
| FINN | 99,873 | 939,852 | 3,789 | 1.6054 |
| Direct HLS | 31,683 | 545,151 | 3,783 | 0.8933 |
| Direct RTL | 99,873 | 5,165,580 | 3,789 | 8.1065 |

The CPU counter uses a configured 650 MHz and FPGA wrapper uses configured 25 MHz; neither is independently calibrated. Cache/MMU were disabled and interfaces differ. CPU phases include AXI writes, polling and reads, excluding preprocessing, postprocessing and JTAG. FINN and RTL wrapper counters had 36,129 and 198,658 cycles respectively for all sampled frames. HLS did not expose a wrapper count; its recorded zero is not hardware latency. The nominal clock-ratio subtraction in result.json is a rough residual, subject to counter boundary offsets, not a calibrated overhead measurement.

All entries were checked against the previously generated integer reference; the input corpus shares provenance with training and the outputs should not be confused with model accuracy. Script and check-file hashes are included, but raw board records are on the experiment PC and are not included here. Agent development time was not recorded.
