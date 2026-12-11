# Experimental DSE rollback on unsafe loop

This experiment snapshots the function before DSE. If loop perfection rejects an unsafe band after prior DSE mutations, it restores the snapshot and skips DSE for that function. Other failures still propagate. The patch is incremental on the experimental guard and standalone skip patches already documented in the parent branch.

An isolated build is in progress; if it succeeds, `run_tests.py` tries a function with a safe loop followed by an unsafe loop, requires the rollback remark, then compiles and checks native output. It subsequently invokes the same compiler on the full RF frontend and checks 220 real and 32 synthetic inputs. Both are pending. Snapshot restoration applies to DSE state only; upstream and downstream passes may still change semantics. Neither RTL, FPGA latency, nor arbitrary-program correctness has been established. Existing MLIR/LLVM dependencies are reused. No PR was sent.
