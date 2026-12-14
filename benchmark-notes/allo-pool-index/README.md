# Allo average/max pooling coordinate index candidate

Base Allo commit `cd4522690c49caea31ca34b6e1776768470902bb`. This patch is archived on an hls4ml benchmark fork because no Allo fork is connected; it is not a change to hls4ml and no PR was opened.

In actual Allo CPU LLVM execution of width-2051, kernel-1 pooling, FP16 average and maximum pooling each returned 1.0 at position 2049 where the independent input/reference was 2.0; FP32 controls matched all elements. Both original operators represent spatial coordinates in the data type, so 2049 can round to 2048 in FP16.

The [candidate patch](pool-index.patch) changes both pool operators' coordinates to Allo `index`, keeping tensor value types and arithmetic unchanged. Focused CPU LLVM regression: 8/8 tests passed across average/max, FP16/FP32, wide kernel-1 and small padded kernel-3 cases. Separately all four FP16/FP32 average/max kernel-1 cases produced matching LLVM output and HLS C++ emission. This is a focused compiler test; there is no HLS synthesis, RTL, FPGA, full-model accuracy or latency measurement for this patch. Other shapes, dtypes and backends require testing before contribution.

Apply with `git apply pool-index.patch` at the base revision. SHA-256 `69b0524bb4fb4c571739468c4f7dc21e854a0829278b5507035d5e1d1043648a`. The measured interval from this task's specification through focused validation was 87.46 seconds, including waiting; the agent had prior context, so it is not an independent fresh-agent development time.

Remote raw evidence: `engines/allo-pool-index-probe-20261214/result.json`, `engines/allo-pool-index-fix-task-20261214/{pytest.log,result.json,verification.json,events.jsonl}`. The Conv2D counterpart is tracked separately in `bench/allo-index-precision-hypothesis`.

## Average pooling HLS and RTL result

For the same synthetic FP16 width-2051, kernel-1 case on xc7z020 at requested 40 ns, original average pooling failed Vitis HLS C simulation at position 2049 (1.0 vs expected 2.0). The candidate passed all 2051 values in C simulation and Verilog/XSim C/RTL co-simulation; RTL latency was 2052 cycles for one transaction, with no interval measured. Co-simulation command wall time was 60.88 s.

Standalone pre-route HLS estimates: baseline 617 LUT / 249 FF / 2 DSP / 0 BRAM18; fixed 180 LUT / 136 FF / 2 DSP / 0 BRAM18. HLS synthesis wrappers took 54.74 s and 49.25 s respectively on a shared host. The baseline is functionally wrong and these estimates exclude system memory and interface costs. This is one small operator, not a full AI model, physical implementation or FPGA latency proof. Max-pool RTL verification subsequently completed; see below.

## Max pooling HLS and RTL result

For the same synthetic FP16 width-2051, kernel-1 case on xc7z020 at requested 40 ns, original max pooling failed Vitis HLS C simulation on one value. The fixed version passed all 2051 values in C simulation and Verilog/XSim C/RTL co-simulation; one transaction took 2051 RTL cycles. Co-simulation wrapper wall time was 59.14 s.

Standalone pre-route HLS estimates: baseline 517 LUT / 169 FF / 0 DSP / 0 BRAM18; fixed 80 LUT / 28 FF / 0 DSP / 0 BRAM18. HLS synthesis wrappers were 53.43 s and 49.38 s under shared load. The baseline is functionally wrong; resource estimates exclude system interfaces and do not prove timing closure, device fit or full-model latency. All six original/fixed C-simulation and synthesis cases completed; the three fixed cases passed RTL co-simulation.

## INT8 and UINT8 average pooling

An independent width-260, kernel-1 CPU LLVM test with nonoverflowing values found three incorrect nonzero outputs for baseline signed INT8 average pooling and one for baseline UINT8. With the pooling coordinate patch, both matched all 260 input/reference values. This is not an RTL or full-model test. Max pooling also has a distinct integer initialization defect, so the coordinate patch by itself did not correct integer max pooling; see `bench/allo-maxpool-init-fix`.
