# FINN LUTRAM folding: two completed MVAU estimates

The active 8-bit low-PE build with distributed threshold memories has
completed HLS estimates for two MVAUs that correspond to the auto-memory
low-PE build:

| Node | Auto LUT | Distributed LUT | Auto BRAM18 | Distributed BRAM18 |
| --- | ---: | ---: | ---: | ---: |
| MVAU_hls_7 | 14721 | 65675 | 177 | 0 |
| MVAU_hls_8 | 15334 | 68320 | 185 | 0 |

These two distributed-memory estimates alone total 133,995 LUT, versus
230,400 LUT available on ZCU104. This signals a fit risk when the remaining
nodes and weight storage are included. The totals are standalone HLS
estimates, not post-route utilization; the full run is still in progress.
No hardware functional or timing result is claimed. Data is extracted from
the active workspace's HLS XML reports by compare.py.
