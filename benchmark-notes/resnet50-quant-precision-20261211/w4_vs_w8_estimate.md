# Matched-calibration ResNet-50: FINN W4A4 versus W8A8 analytical estimates

Both graphs use the same FP32 checkpoint, 32 calibration inputs, device `xczu7ev-ffvc1156-2-e`, requested 10 ns clock and default folding. W4A4 uses the specifically validated ReduceMean-to-GlobalAveragePool rewrite; the W8 graph has different quantization and graph rewriting. The W4 graph converted to 202 nodes and partitioned into a CPU-side input Transpose followed by one dataflow partition with 201 nodes.

| FINN analytical report | W4A4 | W8A8 |
| --- | ---: | ---: |
| LUT | 51,868 | 88,732 |
| BRAM18 | 6,766 | 20,071 |
| DSP | 21 | 21 |
| Critical-path cycles | 3,758,318,705 | 3,758,317,705 |
| FP32 top-1 agreement, 32 unlabeled images | 0/32 | 25/32 |

A separate HLS device report lists the target as 624 BRAM18, 230,400 LUT and 1,728 DSP. Thus FINN's **analytical** W4 BRAM estimate still exceeds the target capacity; no inference about actual physical fit or timing closure follows without a realizable design and implementation. Neither graph has complete FIFO, converter, host interconnect or system overhead in these figures. The analytical estimator has known omissions, including some elementwise arithmetic and threshold-related LUT contributions; standalone HLS estimates showed substantial differences. These values must not be presented as post-route resource usage.

The cycle figures are FINN estimates under default folding, not RTL simulation or measured latency. At the requested 10 ns clock the W4 critical-path calculation is approximately 37.58 s, but clock closure, runtime scheduling, CPU preprocessing and AXI transfers are unverified. The fact that the estimated cycle counts are similar is a consequence of these model architectures and folding settings, not proof that quantization has no speed impact.

The W4 CPU fake-quant model matched FP32 on 0/32 unlabeled test images, so this is a feasibility experiment for a numerically poor candidate. Three inputs retained top-1 through its experimental graph rewrite, but scores were not bit-identical; no dataset accuracy or general equivalence is established.

The W4 hardware-op conversion step after the rewrite took 232.40 s on a shared host; partition/specialization and estimation then ran as separate recorded stages. These times exclude earlier model work, rewrite, RTL generation, synthesis and place-and-route. W4/W8 source report hashes and stages are in `w4_vs_w8_estimate.json`, with both per-node resource reports retained alongside it.
