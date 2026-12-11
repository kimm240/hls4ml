# FINN ResNet-50 standalone HLS node snapshot

A snapshot of an earlier one-image-calibrated FINN ResNet-50 run contains 116 successful standalone HLS node reports out of 125 expected HLS nodes, with another 75 RTL-template operators outside that HLS count. This is a different calibrated graph from the later 32-image-calibrated W4/W6 experiments. The target is xczu7ev-ffvc1156-2-e, Vitis HLS 2024.2, requested 10 ns. The sum of the 116 recorded node wall times was 11,979 s under shared load; this is not agent development time and excludes other compilation stages.

| Aggregation over same 116 nodes | LUT | BRAM18 | DSP |
| --- | ---: | ---: | ---: |
| Sum of standalone HLS reports | 501,305 | 3,801 | 170 |
| Sum of earlier FINN analytical estimates | 16,614 | 6,642 | 0 |

For the 31 included MVAU nodes specifically, HLS reports sum to 449,966 LUT / 3,702 BRAM18, versus analytical estimates of 16,614 LUT / 6,557 BRAM18. These are not necessarily directly comparable cost boundaries: standalone IP reports, parameter streamers and memory accounting may differ. The large discrepancy makes neither source a trustworthy complete-system utilization prediction on its own. The 116 reports are pre-place-and-route estimates and have not been connected into a full model; adding their numbers is not a top-level synthesized or routed design. FIFOs, width conversion, CPU, control and interfaces are excluded or inconsistently counted. Some RTL operators and HLS nodes are still pending.

Machine-readable per-node records, individual report hashes and reproduction script: benchmark PC `resnet50_comparison/finn/realcal_hls_ip_snapshot_116plus_20261211/`. No FPGA latency or PR.
