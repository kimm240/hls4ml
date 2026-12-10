# Integer prefix experimental revision

This revision extends the previous narrow patch to `arith.addi` as well as `arith.muli` and `arith.index_cast`, when all uses are within the child loop. On generated native C++, the formerly failing `addi-counterexample.mlir` now has 0/1024 mismatches (formerly 744/1024). The original prefix, index-cast, and nonzero-bound sentinel tests also each have 0/1024 mismatches on this build.

These tests cover only small programs and native C++ execution. Other operations and effectful or memory-dependent prefixes remain unaddressed; this is not a general legality analysis. The earlier 220-input full-model result used the previous revision; this revision has not yet been validated on the full model or RTL. No upstream PR has been made.
