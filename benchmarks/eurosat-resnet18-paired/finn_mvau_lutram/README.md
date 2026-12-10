# FINN MVAU4 threshold memory: LUTRAM experiment

The PE=1 MVAU_hls_4 from the EuroSAT FINN streaming graph was synthesized
separately after adding the same HLS bind_storage directive that FINN emits
for ram_style_thresholds=distributed. Otherwise this trial copied the
generated top source, threshold data, clock and target from the auto-memory
trial. Both use xczu7ev-ffvc1156-2-e, 10 ns, Vitis HLS 2024.2.

| HLS estimate, one IP | Auto threshold memory | Distributed threshold memory |
| --- | ---: | ---: |
| BRAM18 | 163 | 0 |
| LUT | 13039 | 24749 |
| FF | 9597 | 15426 |
| DSP | 0 | 0 |

The distributed trial HLS synthesis took 74.94 seconds wall time on a
shared host; the earlier auto flow also included IP export and is not timed
on the same scope. The source-level storage directive should preserve logic
semantics, but this trial did not run RTL equivalence or simulation.
Estimates exclude the decoupled weight memstream wrapper and integrated
system. No place/route timing, whole-model fit or inference latency is
established. The threshold header is not bundled; regenerate the original
FINN low-PE code from the benchmark graph and inputs to reproduce.

A separate whole-model low-PE build now sets distributed threshold memory on
nine MVAU nodes and is running. It also retains decoupled weight memories;
its result and full-model accuracy remain unverified.
