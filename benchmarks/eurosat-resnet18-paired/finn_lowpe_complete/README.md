# FINN low-PE complete estimate build

The PE=1 folding build for the per-channel 8-bit EuroSAT ResNet18 graph
completed the estimate flow in 2224.83 seconds internal wall time (2228.73 s
wrapper wall), while the host was concurrently loaded. The run continues
from a previously rewritten and hardware-converted graph; this is not full
fresh development or complete build-to-bitstream time.

FINN analytical network report estimates 236,968,558 critical-path cycles
and 2.5421 fps steady-state throughput at the 10 ns target. These are
different quantities and are not RTL or board measurements. FINN's analytical
resource total is 6,288 BRAM18, 48,184 LUT and 281 DSP versus 624 BRAM18 on
ZCU104, indicating serious fit risk. Standalone HLS IP reports cover 56 nodes;
their individual BRAM estimates sum to 1,081, and are a different method and
scope from the analytic total. Do not add the two totals: some logic may be
represented in both. Neither is actual post-synthesis or placed utilization.

The CPU graph rewrite/pooling checks were performed previously on 200 samples,
but this folded hardware has not been checked end-to-end in RTL, implemented,
or run on a board. Some CPU graph operators and host interfaces remain outside
the streaming partition. The memory style affects weights and thresholds;
the separate LUTRAM variant is still running. Reports and configuration are
included; models, toolchain, and data are not bundled.
