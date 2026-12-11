# Experimental DSE rollback on unsafe loop

This experiment snapshots the function before DSE. If loop perfection rejects an unsafe band after prior DSE mutations, it restores the snapshot and skips DSE for that function. Other failures still propagate. The patch is incremental on the experimental guard and standalone skip patches already documented in the parent branch.

An isolated build is in progress; if it succeeds, `run_tests.py` tries a function with a safe loop followed by an unsafe loop, requires the rollback remark, then compiles and checks native output. It subsequently invokes the same compiler on the full RF frontend and checks 220 real and 32 synthetic inputs. Both are pending. Snapshot restoration applies to DSE state only; upstream and downstream passes may still change semantics. Neither RTL, FPGA latency, nor arbitrary-program correctness has been established. Existing MLIR/LLVM dependencies are reused. No PR was sent.

Review note: the prototype communicates the unsafe condition using an experimental function attribute. A preexisting attribute of the same name could confuse failure classification; a production change should use an explicit typed return value rather than an IR marker. This is an identified limitation, not yet a tested exploit or an upstream-ready design.

The initial compiler build completed in 276.99 s. On the mixed safe/unsafe loop input, the rollback remark appeared, the pipeline generated native C++, and all 1,024 outputs matched. This is one constructed numerical test and does not independently establish that every possible intermediate mutation was restored. The full RF validation remains in progress. See `build_result.json`, `mixed.mlir` and `mixed_result.json`.
