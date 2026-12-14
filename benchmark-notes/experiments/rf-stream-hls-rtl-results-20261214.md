# RF FP32 streaming: full-model HLS and RTL results

Vitis HLS 2024.2, target `xc7z020-clg400-1`, requested 40 ns. This is the agent-adapted FP32 RF graph with candidate conversion fixes; it is not the integer FPGA board model. See the existing experiment artifacts on this branch for model preparation, testbench and host comparison.

| Measurement | Result | Scope |
|---|---:|---|
| HLS synthesis wall time | 296.72 s | shared host, `synth_time.txt` |
| HLS estimated LUT / FF | 515,379 / 238,048 | device 53,200 / 106,400 |
| HLS estimated DSP / BRAM18 | 650 / 576 | device 220 / 280 |
| HLS estimated clock | 27.136 ns | target 40 ns, not post-route timing |
| HLS estimated latency / interval | 9,120 / 8,840 cycles | dataflow estimate, not measured RTL |
| XSim C/RTL co-simulation | pass, 3 inputs and 33 scores at 1e-4 | 2,553.21 s wall time; report latency and interval NA |

Resource estimates exceed the target; neither board fit nor routed performance is established. Three inputs are a limited functional test, not a dataset accuracy measurement. FPGA core time, transfer costs, CPU partitions and end-to-end system performance are not measured. Host-only accuracy and model adaptation are documented separately on this branch.

The associated parallel integration run failed with `HLS 200-103` out of memory while generating RTL after 4,553.23 s, reporting peak allocated memory 18.396 GB; it provides no finished resource or RTL result. The full-model resource-strategy synthesis was still running when this note was recorded.

Remote evidence root: `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/`. Under `hls4ml_stream_fix_synth/`, inspect `synth_time.txt`, `cosim_time.txt`, `cosim.log`, `rf_square_prj/solution1/syn/report/rf_square_csynth.rpt`, and `rf_square_prj/solution1/sim/report/rf_square_cosim.rpt`. The parallel failure is in `hls4ml_integration_synth/synth.log`. Times were recorded under concurrent workload and are not independent agent development times.
