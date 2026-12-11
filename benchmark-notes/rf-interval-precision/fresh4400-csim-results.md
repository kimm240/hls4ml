# Full RF C simulation on the same 4,400 inputs

The narrower-accumulator hls4ml RF project completed Vitis HLS host C
simulation on all 4,400 existing RadioML fixture frames. The 48,400 integer
scores matched the saved reference fixture. A second comparison read the
three physical board result files directly: FINN, direct HLS and direct RTL
each matched all 48,400 C-simulation scores.

The original fixture input bytes were independently compared with the FINN
board's batch inputs (1,126,400 bytes), and the HLS testbench's
channel-order transpose was checked for all 4,400 frames.
Input byte SHA-256:
`6925539e96f27ef498ab8a43811e24be0ed5b057487e7ce4518424f2acc03fb4`.

The complete command wall time, including test data preparation and result
checking, was 159.907 s on a shared host. Its child processes used 159.394 s
user CPU and 1.354 s system CPU. This is C simulation runtime, not FPGA
latency, agent development time or independent validation on another dataset.

No full-model RTL cosimulation, synthesis, routed resource or board result
exists yet for this hls4ml variant. A matching output on these samples does
not prove equivalence for every possible INT8 input. The synthesis is queued.
