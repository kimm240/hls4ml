# Full-model diagnostic with compact convolution buffers

The corrected hls4ml EuroSAT project generated 20 expanded convolution
buffer classes. A static checker compared every generated assignment with
a compact index formula: 14,689,024 assignments across all 20 classes, with
zero mismatches, and checked each partition/index occurs once. This verifies
buffer address/zero mappings, not complete model arithmetic or RTL.

A separate project copy was generated only after this check, replacing these
20 classes with the compact loop. The generated header shrank from
443,426,045 to 25,824 bytes. Full-model C simulation for three held-out
images has started with a 12 GiB virtual-memory limit; numerical results are
pending. The original project was preserved. The prior first-layer test
compared compact and expanded output exactly for one image, but that is not a
whole-model validation.

This is an experimental diagnostic transformation specialized to these 20
fixed 2D configurations, not a general hls4ml patch or a proven synthesis
optimization. Scripts depend on the original generated project, model,
fixtures and Vitis installation, none bundled. See manifest and JSON for
configuration coverage.

The repaired-name compact C simulation produced a first-image prediction
different from FP32 (CPU class 4, fixed<16,6> output class 1); remaining
samples are running. A separate copy replaces 25 generated default
ap_fixed<16,6> type occurrences with ap_fixed<24,12>, leaving other inferred
types unchanged, and is testing the first image. This is an experimental
precision change, not an equivalent fixed-point model or a resource result.
