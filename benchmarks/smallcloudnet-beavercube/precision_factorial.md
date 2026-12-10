
## SmallCloudNet sample 2: four-way partial precision experiment

Same real image, weights, CPU reference, HLS source except for 69 substituted
typedefs; other intermediate types unchanged. Host C simulation only.

| Selected typedef | Integer bits including sign | Fraction bits | CPU pixel-class agreement | Mean abs logit error | Max abs error |
| --- | ---: | ---: | ---: | ---: | ---: |
| fixed<16,6> | 6 | 10 | 84.082% | 0.256939 | 1.104975 |
| fixed<24,6> | 6 | 18 | 100.000% | 0.001437 | 0.006820 |
| fixed<24,12> | 12 | 12 | 98.633% | 0.061590 | 0.306560 |
| fixed<16,12> | 12 | 4 | 1.758% | 1.503156 | 4.923000 |

The fixed<24,6> run preserves the baseline integer range while increasing
fractional precision, and improves this example substantially; fixed<16,12>
increases range while losing fractional bits and performs much worse. This
supports sensitivity to fractional precision in this one intervention, not a
proof of the responsible layer, absence of overflow, or general accuracy.
Input, output and parameter typedefs changed together, accumulator types
were not regenerated, and images are exploratory, with preprocessing and
training overlap uncertain. Paths: hls4ml_real_sample2_fixed24_6_diagnostic_20261210,
hls4ml_real_sample2_fixed16_12_diagnostic_20261210 and the 24,12 diagnostic.
No RTL or FPGA result is implied. The additional diagnostic build/sim wall
times were 299.76 s (24,6) and 261.59 s (16,12), on a concurrently loaded host.
