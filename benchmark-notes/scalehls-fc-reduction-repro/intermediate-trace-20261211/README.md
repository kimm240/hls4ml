# Full RF ScaleHLS classifier-input trace

The previously tested FC-interchanged RF source matched its reference, but ScaleHLS-generated native C++ failed 2,420/2,420 output comparisons on 220 real inputs. This diagnostic instruments the generated `v3[8][128]` array immediately before the FC layer and the source `r2[8][128]` array at the corresponding point, then compares 1,024 integer activations for one identical input. The array mapping is based on source inspection. If they already differ, the mismatch precedes the classifier; agreement for this input would instead direct attention to the classifier or output handling. One case does not prove equivalence for all inputs.

The first invocation failed due to a trace-harness Python syntax error and is separately recorded in `timing/scalehls_fc_interchange_trace_20261211.json`. The corrected retry is compiling the instrumented generated code with `-O0`, a 6 GiB virtual-memory cap, and low priority; it was still running when this note was written. No trace result, RTL, FPGA latency or development-time claim is available yet.

Reproduction requires the original workspace generated ScaleHLS C++, instrumentable reference/weights, test input, GCC and AMD HLS headers. Paths are fixed to that workspace and these large artifacts/tools are not bundled. Instrumentation changes native execution and its timings must not be used as FPGA performance. No PR was sent.


## First trace result

The corrected retry compiled the instrumented generated C++ at `-O0` in 81.76 seconds under concurrent load. For the selected real RF input, 453/1,024 mapped FC-input activations matched and 571 differed; the maximum absolute activation difference was 11. The final 11 outputs also differ. Assuming the inspected `v3` to `r2` mapping is correct, the discrepancy arises by the input to the FC layer, so changing only the final FC cannot resolve this case. This single trace does not identify the first failing operation or prove general behavior. See `first_trace_result.json`.

A follow-up `run_multitrace.py` is compiling to compare five source arrays (`head`, final reused `a` and `b`, `r1`, `r2`) with generated arrays mapped by allocation and last-write inspection. The mapping is a hypothesis to be checked, and final `a`/`b` refer to the second residual block. The follow-up completed; see the results below.


## Five-array trace and first-head pattern

For the same real input, the inspected mapping gave matching counts out of 1,024: head 688, final reused a 542, final reused b 114, r1 412, r2 453. The first convolution head already differs. Its 336 mismatches are exactly channels 0, 4 and 6 at positions 16–127 (112 each); the first spatial tile matched. Inspection found generated threshold-base expressions carrying a value between even/odd channel work across spatial tiles (`head_pattern.json`). That is a plausible explanation for this pattern, not yet a proven compiler root cause; the names were mapped by allocation/last-write inspection and only one input was traced.

A manual counterfactual (`run_manual_threshold_probe.py`) changes just two generated C++ threshold-base expressions and compares the five arrays again. This is a diagnostic edit of one generated file, not a compiler patch. The counterfactual completed; see below. Broader verification and a compiler fix are pending. No RTL or FPGA claim is made.


## Manual two-expression counterfactual

With only the two inspected generated C++ expressions replaced by their per-channel base values, the first-head trace improved from 688/1,024 to 1,024/1,024 equal activations on the selected frame. However, later arrays still differed (a 542/1,024, b 66/1,024, r1 400/1,024, r2 449/1,024) and 0/11 final outputs matched. This supports the first-head threshold-base hypothesis for that input while demonstrating additional errors remain. The edit is a one-off change to generated code, not a valid general compiler fix, and the array mapping remains based on inspection. See `manual_threshold_probe_result.json`.

## First residual block trace

Following the first-head manual edit, one input produced 1,024/1,024 matching head activations, 902/1,024 in the first residual convolution and 131/1,024 in the next convolution. The first residual convolution mismatch starts at spatial position 8 for channel 0. Generated code shows an analogous cross-tile chain of threshold bases; a second manual counterfactual is under test. This is a diagnostic hypothesis based on one input and inferred array mappings, not a compiler fix. See `residual1_trace_result.json` and `run_residual1_trace.py`.

## First residual threshold-base counterfactual

Replacing eight additional first-residual generated C++ threshold-base expressions with their intended channel offsets resulted in 1,024/1,024 matching first-residual first-convolution activations on the same single frame (previously 902/1,024). The next convolution still matches only 352/1,024, with 672 differing, and final outputs still differ. This manual generated-code edit is not a compiler fix; equivalence beyond this input is unproven. Compilation took 75.13 seconds under concurrent load and is not an FPGA performance measurement. See `residual1_manual_base_result.json` and `run_residual1_manual_base.py`.

## Second residual convolution counterfactual

After the previous manual changes, replacing four threshold-base expressions in the second convolution yielded 1,024/1,024 matching values for head, first residual first convolution and first residual second convolution on the same single frame. This remains a manual generated-code counterfactual, not a compiler fix, and does not establish full-model correctness. The first probe invocation failed because the script regex was wrong; that failure is recorded separately. `residual1_conv2_manual_result.json` contains the successful retry and final outputs.

## Whole-model threshold-base counterfactual

Replacing all 26 inspected threshold-base expressions in the generated C++ yielded exact integer output agreement for 2,420/2,420 scores on 220 real inputs and 352/352 scores on 32 synthetic edge-case inputs. The original generated C++ matched 0/2,420 on the real set. This is strong evidence that these generated-code expressions explain these observed mismatches, but the manually edited generated C++ is not a compiler fix, other inputs may fail, and no RTL, timing or resource result follows. The `-O0` native compile took 75.23 seconds under concurrent load; native execution took 15.55 and 2.28 seconds, respectively, and these numbers are not FPGA latencies. See `run_all_threshold_manual.py` and `all_threshold_manual_result.json` for edits, input hashes and timings. Finding and testing a general compiler-level correction remains necessary.

## Existing experimental compiler guard and independent recheck

An earlier experimental compiler build already implements conservative `AffineLoopPerfection` checks and recomputation of eligible pure arithmetic / stable direct reads, alongside additional reduction, exploration and QoR changes. Its full RF generated native binary was previously tested successfully; the existing executable was re-run here and again matched all 2,420 real and 352 synthetic scores using the same hashed inputs and references as the manual counterfactual. See `guarded_native_recheck_result.json` and `run_guarded_native_recheck.py`. Binary and generated C++ hashes match the earlier manifest. The executable was not rebuilt in this recheck; the current compiler hash is recorded for identification only and does not prove which compiler binary produced the saved executable. The exact contribution of each compiler modification is not established by this comparison. The candidate code, tests and earlier results are on branch `bench/scalehls-perfection-stable-local-read`. The candidate remains experimental, and a narrow upstream-ready fix, full RTL cosimulation, resource figures and latency remain unproven.

## Fresh guarded compiler invocation

A fresh invocation of the current experimental guarded compiler and translator on the same RF frontend succeeded, and its newly generated native C++ matched 2,420/2,420 real and 352/352 synthetic scores. Compiler optimization took 121.43 s, native C++ compilation 26.98 s, and the wrapper covering optimization through native verification took 149.53 s under concurrent load. This excludes earlier source/frontend preparation and is neither agent development time nor FPGA latency. The fresh generated C++ SHA-256 is `dc61f6b9f4887ff7165121b4207a639c24f5e6242efd1c41536a5b3fecabe900`, differing from the earlier generated file's hash even though the selected outputs match. Input hashes, current tool binary hashes, a current worktree diff, script, result and timing are recorded. The compiler binary itself was not rebuilt from the saved source snapshot, and multiple experimental compiler changes remain combined; the result is not an isolated upstream fix or RTL proof. Separately, rerunning existing minimal loop-perfection binaries gave 744/1,024 mismatches for baseline versus 0/1,024 for the candidate (`prefix_recheck_result.json`); those binaries were not rebuilt in that recheck.

## Clean-source build and subsequent RF check

An isolated source archive at base `b69f334c9c122fad3759fcf388d3f039689b6fc0` with `freshcompiler_worktree.patch` applied is being compiled in the existing ScaleHLS container with a 3 GiB memory/swap cap and one build job. If and only if that build succeeds, `queue_clean_source_rf.py` invokes the newly built optimizer and translator on the full RF frontend, then checks 220 real and 32 synthetic inputs. Both build and RF results were pending when this paragraph was written. `run_clean_source_build.py` is a sanitized reproduction script using noninteractive sudo; authentication needs to be configured separately. The dependency MLIR/LLVM build and container are preexisting, so this is a clean project-source build, not a fully hermetic toolchain rebuild.

The clean project-source build completed in 277.60 s. Its optimizer SHA-256 `b57262da6ca6c43b0c0c03ffcfb3f90cb098ae09131e027699491a8ed014f38f` and translator SHA-256 `8df1f6cb0f68a1952a1b828ce859eb4f484b5163ade6daf01518709b74f4ba4c` exactly match the previously used binaries, supporting provenance for that earlier invocation in this environment. The full RF run using the newly built binaries is in progress; upon passing its independent semantic audit, a separate comparison to recorded 4,400-frame physical FINN board outputs is queued. See `clean_source_build_result.json`, `audit_clean_source_rf.py` and `queue_clean_source_vs_finn_4400.py`. Dependencies are reused; this is not a fully hermetic build or an upstream-ready isolated patch.

## Clean-source RF validation and 4,400-frame cross-path comparison

The newly built compiler completed full RF optimization and native C++ generation. Its native result matched 2,420/2,420 scores on 220 real inputs and 352/352 on 32 synthetic inputs; the independent audit verified the semantic results. Optimization took 121.95 s, C++ compilation 24.32 s and the end-to-end wrapper 147.41 s, excluding source/frontend and clean compiler build. The subsequent native C++ run matched all 48,400 scores produced by the existing physical FINN board run on the same 4,400 inputs; fixture inputs and board outputs were checked before comparison. Its 17.84 s process wall time is not FPGA latency. These runs do not test ScaleHLS-generated RTL or hardware and do not prove general accuracy. See `clean_source_rf_result.json`, `clean_source_rf_audit.json`, `clean_source_rf_timing.json`, and `clean_source_vs_finn_4400_result.json`.

## Compatibility with an existing upstream test

The existing `test/Transforms/Loop/affine-loop-perfection.mlir` command succeeded with the baseline optimizer and its output passed the existing FileCheck (exit 0). The guarded candidate rejected it with exit 1 at a mutable argument `affine.load`, reporting an unsupported boundary operation. Thus this experimental guard changes existing behavior and cannot be treated as drop-in compatible or upstream-ready. The baseline FileCheck verifies expected IR shape, not semantic correctness; this check does not prove that accepting the transformation is safe, or that rejection is overly conservative. A correct fix needs dependency and alias analysis, or an explicitly reviewed change in supported behavior, with semantic regressions and existing tests addressed. See `existing_test_compatibility_result.json` and `run_existing_test_compatibility.py`.

A subsequently constructed mutable-prefix test shows an actual unsafe case: original native C++ produces 0/1,024 mismatches, baseline perfection plus tiling produces 744/1,024, and the candidate rejects the operation. See sibling `mutable-prefix-20261211`. This supports requiring a safety check for this case, but does not prove the exact original upstream test is unsafe or that every mutable-load rejection is necessary.

An initialized integer analogue closer to the upstream test also exposed an error without tiling: original C++ matches all 64 outputs, standalone baseline loop perfection mismatches 64/64, and the guarded candidate rejects the prefix load. The transformed suffix uses the re-read value from the last inner iteration instead of the original prefix value. This is a constructed analogue and not a semantic execution of the exact upstream test. See sibling `upstream-like-semantic-20261211`.
