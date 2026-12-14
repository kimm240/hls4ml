# Allo average/max pooling coordinate index candidate

Base Allo commit `cd4522690c49caea31ca34b6e1776768470902bb`. This patch is archived on an hls4ml benchmark fork because no Allo fork is connected; it is not a change to hls4ml and no PR was opened.

In actual Allo CPU LLVM execution of width-2051, kernel-1 pooling, FP16 average and maximum pooling each returned 1.0 at position 2049 where the independent input/reference was 2.0; FP32 controls matched all elements. Both original operators represent spatial coordinates in the data type, so 2049 can round to 2048 in FP16.

The [candidate patch](pool-index.patch) changes both pool operators' coordinates to Allo `index`, keeping tensor value types and arithmetic unchanged. Focused CPU LLVM regression: 8/8 tests passed across average/max, FP16/FP32, wide kernel-1 and small padded kernel-3 cases. Separately all four FP16/FP32 average/max kernel-1 cases produced matching LLVM output and HLS C++ emission. This is a focused compiler test; there is no HLS synthesis, RTL, FPGA, full-model accuracy or latency measurement for this patch. Other shapes, dtypes and backends require testing before contribution.

Apply with `git apply pool-index.patch` at the base revision. SHA-256 `69b0524bb4fb4c571739468c4f7dc21e854a0829278b5507035d5e1d1043648a`. The measured interval from this task's specification through focused validation was 87.46 seconds, including waiting; the agent had prior context, so it is not an independent fresh-agent development time.

Remote raw evidence: `engines/allo-pool-index-probe-20261214/result.json`, `engines/allo-pool-index-fix-task-20261214/{pytest.log,result.json,verification.json,events.jsonl}`. The Conv2D counterpart is tracked separately in `bench/allo-index-precision-hypothesis`.
