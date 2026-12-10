## RF ResNet same INT8 graph: four routed implementations on ZCU104

All use the same model-specific quantized QONNX graph and parameters, target
xczu7ev-ffvc1156-2-e, nominal 10 ns clock, Vivado/Vitis HLS 2024.2. OOC
implementations are not a complete system, board run, or system timing signoff.
Data-transfer interfaces, simulation stimuli and measured phases differ.

| Route | RTL functional check | RTL cycles | Routed LUT | FF | DSP | BRAM tiles | URAM | OOC WNS |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agent direct RTL | 220 inputs, 2,420 outputs match native reference independently checked against QONNX | 198,656 compute cycles per input; load/read excluded | 7,893 | 326 | 4 | 0 | 0 | +2.151 ns |
| Agent direct HLS, dynamic bounds | 5 inputs, 55 outputs match QONNX | 252,353–252,378; AXI simulation model | 2,858 | 3,922 | 4 | 16.5 | 0 | +4.410 ns |
| Agent direct HLS, static bounds | 5 inputs, 55 outputs match QONNX | 20,993–21,018; AXI simulation model | 5,845 | 6,196 | 72 | 29 | 0 | +2.890 ns |
| FINN generated RTL | 3 inputs, 33 outputs match QONNX | 36,131 single-frame simulation, different stimulus | 17,839 | 5,752 | 1 | 5 | 1 | +4.499 ns |

The direct RTL has custom local input-write and output-read ports; XSim count
excludes 256 input writes and 11 output reads. Direct HLS uses AXI masters;
FINN uses streams and model-specific integer lowering with host quantization.
Consequently these are not end-to-end CPU/FPGA latency or fair interface-
matched compiler efficiency rankings. Static and dynamic HLS are different
architectures; static 20,976-cycle HLS estimate was near its RTL result, while
dynamic top-level latency was unknown. None has post-route functional or timing
simulation, a board runtime, or full signal-distribution verification.

Direct RTL OOC synth-design plus report/checkpoint was 118.506 s, followed by
opt/place/route 74.207 s; complete Vivado invocation 205.22 s. HLS implementation
invocations including synthesis and packaging were 362.11 s (dynamic) and
531.58 s (static). FINN's separately measured stitched synthesis/route stage
was 843.43 s with child IPs already generated. These stages are not identical,
and shared-host wall times are not controlled tool or developer benchmarks.
WNS is a limited OOC internal-clock result. HD.CLK_SRC is unset and external
I/O/CPU/clock-tree constraints are absent; positive WNS is not board timing
closure. No meaningful independent fresh-agent development times were recorded.

Direct RTL synthesis log confirms all six ROM initialization files were read;
its utilization report shows no black boxes. Asynchronous storage inferred
2,556 LUT-as-memory at synthesis and no BRAM; RTL arrays and ROM implementation
are part of this OOC design. Route artifacts: rf/direct_rtl_integer8_20261210,
rf/direct_integer8_finn_matched_20261210, rf/direct_integer8_static_bounds_20261210,
and rf/finn/output_integer8_fast. The shared DPU remains separately reported
because it uses different quantization and CPU fallback.
