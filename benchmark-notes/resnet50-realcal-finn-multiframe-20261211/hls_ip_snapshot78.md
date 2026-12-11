# FINN ResNet-50 partial HLS IP synthesis snapshot

At this snapshot, 78 of 125 HLS nodes completed with no recorded node failures; the graph also includes 75 RTL-template nodes. These are separately synthesized operators, not a connected full model. This uses the earlier one-image-calibrated model, not the later matched-calibration graph.

| Measurement over the 78 reported nodes | Value |
| --- | ---: |
| Sum of standalone HLS pre-route LUT estimates | 346,292 |
| Sum of standalone HLS pre-route BRAM18 estimates | 2,198 |
| Sum of FINN analytical LUT estimates for these nodes | 10,226 |
| Sum of FINN analytical BRAM18 estimates for these nodes | 1,992 |
| Sum of recorded per-node elapsed times | 5,974.48 s |
| Median node elapsed time | 44.42 s |

The accounting boundaries of FINN's analytical estimates and HLS standalone reports differ; some streamers, converters, FIFOs and control are not included. Sums are not placed-and-routed device usage, and should not be used as a full-design fit result. HLS timing is a shared-host measurement with a 6 GiB per-process cap and excludes model development, other operators and place and route. The script also includes a small set of explicitly marked reused IPs; inspect each row before interpreting durations. The earlier analytical figures predate estimator fixes in other branches.

A separate full 56×56 feature-map XSim job for MVAU_hls_1 has been queued, but was waiting for available memory at the time of writing. The only completed MVAU RTL test remains one pixel, not the entire layer. Raw per-node report paths and SHA-256 values appear in `hls_ip_snapshot78.json`; the reports themselves remain on the experiment PC.
