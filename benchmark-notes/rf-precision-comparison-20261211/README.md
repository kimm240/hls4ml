# RF hls4ml precision experiment: evidence and limits

The original full-model hls4ml synthesis is generating RTL for intermediates including `ap_fixed<70,70>` and has reported extremely high estimated fanout. That original synthesis has not completed; neither routed resources nor timing can be inferred.

A separate experimental full-model implementation uses signed INT8 input, static transpose and narrower accumulators. A conservative interval calculation over its generated constants gives the following bounds. The bounds assume the listed graph edges and threshold ranges, independently bounded inputs, padding that includes zero, and output-major weight indexing. They are conditional calculations, not a proof of complete graph or RTL correctness.

| Generated operation | Lower bound | Upper bound | Signed bits required by calculation | Configured bits |
|---|---:|---:|---:|---:|
| conv48 | -62,263 | 62,177 | 17 | 19 |
| conv49 | -148,665 | 91,800 | 19 | 19 |
| conv50 | -52,020 | 104,040 | 18 | 19 |
| conv51 | -136,680 | 141,780 | 19 | 19 |
| conv52 | -111,690 | 158,100 | 19 | 19 |
| dense47 before output bias | -8,682,240 | 5,255,040 | 25 | 25 |

For the same 4,400 input frames, the experimental HLS C simulation produced all 48,400 scores identical to each of the existing FINN, direct HLS and direct RTL board result files. A further 32 synthetic extreme-input cases produced 352/352 matching scores. These tests are not exhaustive full-model proof, FPGA results for the experimental path, or evidence of its synthesis/resource/timing outcome. It is an alternate implementation, so a 70-bit original intermediate and the narrowed accumulators are not a direct like-for-like resource measurement. Its synthesis is queued behind prior tasks and its RTL co-simulation awaits that synthesis.

Original workspace evidence: `rf/hls4ml_rf_interval_precision_20261211/generated_accumulator_bounds.json`, `fresh4400_board_comparison.json`, `extreme32/result.json`, `synth_queue.json`, `rtl_cosim3/status.json`, and the original project's Vitis HLS log. Files in this note describe the state observed on 2026-12-11; running jobs may change state later.

## Additional synthetic INT8 check

On 2026-12-11 a deterministic 1,024-frame test (seed 20261211; uniform INT8 plus inputs concentrated at extremes) compared the previously built HLS C simulation executable with the existing native integer reference: 11,264/11,264 scores matched, with zero mismatched frames. The HLS executable and reference hashes, input hash and precise scope are in `random_int8_1024_result.json`; the companion script requires the original workspace, previously generated C simulation executable and weights, and native reference. It is not standalone with the note files alone. The reused HLS executable took 31.60 s on a loaded host; this is host simulation wall time, not FPGA latency or compilation time. Synthetic testing is not exhaustive proof or a model accuracy measurement.
