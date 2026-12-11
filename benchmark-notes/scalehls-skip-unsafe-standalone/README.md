# Experimental standalone ScaleHLS loop fallback

The existing experimental guard rejects loop bands it cannot safely perfect and makes the standalone pass fail. This experiment changes only that standalone pass to leave a rejected band unchanged and continue. It is applied on top of the previously recorded combined guard patch; it is not a complete independent upstream patch.

The source build completed in 274.04 s with a memory cap and prebuilt MLIR/LLVM dependencies. Six native numerical cases passed:

| Case | Mismatches |
|---|---:|
| Initialized upstream test | 0 / 1,024 |
| Mutable prefix | 0 / 1,024 |
| Mutable prefix followed by tiling | 0 / 1,024 |
| Safe pure prefix followed by tiling | 0 / 1,024 |
| Initialized upstream test followed by tiling | 0 / 1,024 |
| Upstream-like three-loop case followed by tiling | 0 / 64 |

The mutable-prefix pass emitted the guard remark and the pure-prefix pass produced optimized IR without the scalar buffer. These selected tests do not establish safety for arbitrary later transformations, DSE, full models, RTL or FPGA execution. The DSE path is unchanged and can still fail on rejected bands. Existing upstream FileCheck expects transformed IR and would require an explicitly reviewed compatibility decision. The patch and scripts require the earlier workspace and prebuilt toolchain. See build and test JSON files for all exits, timings and limitations. No PR was sent.
