# Mutable prefix load: semantic counterexample

In `input.mlir`, each outer-loop iteration reads `out[c,0]` once; the inner loop then adds that initial value to each element and writes it back, including `out[c,0]`. The test initializes `out[c,p]=100*c+p`, so correct final values are `200*c+p`.

| Flow | Outcome |
|---|---|
| Original MLIR translated to native C++ | 0 / 1,024 mismatches |
| Baseline ScaleHLS loop perfection, then tile size 4, translated to native C++ | 744 / 1,024 mismatches |
| Experimental guarded loop perfection | rejects the mutable prefix load with diagnostic |

The baseline optimizer used here has an unrelated QoR estimation change; only standalone loop-perfection and tiling passes are invoked. The candidate contains multiple experimental changes. These results establish a concrete correctness problem for this constructed mutable-load pattern and demonstrate rejection prevents this path in the candidate. They do **not** prove the exact existing upstream test is unsafe or that all rejected mutable loads are unsafe. Both output comparisons are host C++ runs, not RTL simulation or FPGA latency. Commands, exit codes and timing are recorded in `run.py` and `result.json`; reproduction requires the specified ScaleHLS workspace and AMD HLS headers. No PR was sent.
