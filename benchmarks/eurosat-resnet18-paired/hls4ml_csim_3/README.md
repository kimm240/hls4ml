# hls4ml whole-model C simulation: three-image result

The generated hls4ml fixed-point C model was run with unlimited stack after
the initial default-stack run segfaulted. It completed normally in 1541.25 s
on a concurrently loaded host. Against the existing float CPU reference for
held-out indices 0, 79 and 159, the top-1 predictions disagreed on all three.
Max absolute logit difference was 6.32915; mean was 2.54362. C simulation
completion therefore does not establish model correctness, and synthesis was
skipped by the verification gate.

This compares fixed-point HLS to FP32 CPU and does not identify the cause:
fixed-point precision, configuration, conversion, layout, and other causes
remain under investigation. First-convolution isolation is running separately.
No post-route resource use, FPGA latency or board inference is claimed.

The scripts reference the original remote workspace paths and depend on
generated sources, the original test subset and CPU reference. Logs and the
three raw C-simulation predictions are included as evidence.

## Subsequent structural finding

The generated project contains eight convolution output arrays consumed by
later nodes without corresponding generated producer calls. For example,
layer55_out and layer58_out are declared and consumed but never assigned by a
convolution call in eurosat_resnet18.cpp. The relevant prepared ONNX weight
initializer names start with digits. A consistent name-normalization retry
is in progress; this correlation does not yet establish the underlying
converter defect. The missing producers invalidate attributing this result
solely to fixed-point precision and must be repaired before model comparison.
