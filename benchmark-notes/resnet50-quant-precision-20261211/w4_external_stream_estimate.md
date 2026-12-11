# W4 ResNet-50: hypothetical external weight streams

Starting from the same W4A4 FINN partition and default folding, this calculation changes all 54 MVAU nodes' `mem_mode` attributes to `external` **in memory for analysis only**, then asks FINN for another estimate.

| FINN analytical estimate | Original memory mode | Hypothetical external weights |
| --- | ---: | ---: |
| BRAM18 | 6,766 | 539 |
| LUT | 51,868 | 51,868 |
| DSP | 21 | 21 |

The target report lists 624 BRAM18. The 539 estimate leaves only 85 in this calculation and excludes the weight fetchers, arbitration, buffering, width converters and full-system interconnect. FINN's estimates have known omissions; this is **not a claim of physical fit**. The modified model was not generated as RTL, connected to external memory, synthesized or simulated.

For this specific uncached streaming schedule, assume each MVAU consumes its complete `MW × MH` quantized weight matrix once for every input vector, with 4/8-bit weight widths taken from the graph. Summing the ideal bits across the 54 MVAUs gives **2,044,592,128 bytes per inference** (about 2.04 GB decimal), before stream padding, protocol or DDR overhead. This is an ideal lower bound for *that assumed weight-replay schedule*, not a universal lower bound: a different architecture can cache or reuse weights. No measured memory bandwidth or end-to-end latency is available.

The W4A4 candidate matched FP32 top-1 on 0/32 unlabeled images. Lower estimated memory use does not solve this model-quality problem. See `w4_external_stream_estimate.py` and `w4_external_stream_estimate.json` for per-node dimensions and assumptions. A separate mixed/per-channel model, which matched FP32 on 6/32, is undergoing its own FINN graph-conversion attempt; no success or hardware result is claimed.
