# FINN low-PE distributed-threshold estimate build

The 8-bit EuroSAT low-PE FINN estimate flow with distributed threshold
memory completed in 2098.11 seconds internal wall time (2101.87 seconds
wrapper wall) on a shared host. It continues from an experimentally
rewritten/hardware-operator graph; it is not a bitstream or board run.

| Estimate | Auto threshold memory | Distributed threshold memory |
| --- | ---: | ---: |
| FINN analytical total LUT | 48184 | 321112 |
| FINN analytical total BRAM18 | 6288 | 6288 |
| FINN analytical total DSP | 281 | 281 |
| Standalone HLS IP LUT subtotal (56 nodes) | 164743 | 341001 |
| Standalone HLS IP BRAM18 subtotal (56 nodes) | 1081 | 53 |

The device has 230400 LUT and 624 BRAM18. Both analytical totals exceed
BRAM; the distributed analytical LUT total also exceeds the device. The HLS
subtotal covers only 56 HLS nodes and excludes other system components; it
must not be added to the analytic total because scopes and models overlap.
Neither is placed utilization, and estimate accuracy is unverified.

FINN estimates the same 236,968,558 critical-path cycles and 2.542 fps
steady-state for both; these are analytical, with no external-memory or
host-transfer measurement. The RTL and board have not validated the complete
model. The prior three-/200-sample graph-rewrite checks are CPU only. The
build read its input graph before a later unrelated path error overwrote that
generated input; reports and logs are preserved.
