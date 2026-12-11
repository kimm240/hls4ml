# Experimental ScaleHLS patches: review archive

These files are stored on an hls4ml benchmark fork because a ScaleHLS fork is not available through the connected account. They are patches against ScaleHLS, not changes to hls4ml. No PR has been opened. The bundle is experimental and is not claimed to be ready for upstream contribution.

Base ScaleHLS commit: `b69f334c9c122fad3759fcf388d3f039689b6fc0`. Apply in numeric order in a clean ScaleHLS checkout:

```sh
git checkout b69f334c9c122fad3759fcf388d3f039689b6fc0
git apply /path/to/01-experimental-base.patch
git apply /path/to/02-standalone-skip.patch
git apply /path/to/03-dse-rollback.patch
git apply /path/to/04-typed-status.patch
```

The first patch contains multiple experimental changes, not just the mutable-load guard. The second skips preflight-rejected bands in the standalone pass. The third restores the function snapshot when DSE encounters an unsafe band, and the fourth passes that status explicitly. Do not assume this bundle is a minimal fix.

On the experiment PC, applying all four patches to a clean archive succeeded. Its tracked file contents matched the source tree used for the typed-status experiment except for two CMake tool-target files that rename the optimizer and translator binaries for isolation. Those renames are not in this patch archive, so the normal executable names will be produced. This is a source comparison, not a fresh build of this exact archive.

- Base patch SHA-256: `f093c03aa4ca346cc93d6506a5ca85df62111eb2063881c4de9ca4b8bf7ad709`
- Skip patch: `32a8ff7772a7d6c2048892ba55e1ec69906794ce7b7a347b4715a249d44af121`
- Rollback patch: `4ddadda6783f872703ec5d0f06b047ab3f43b6d1293e7524800cd69592cad2de`
- Typed-status patch: `46bf613ba81f04b32af1515faae3319d8a619d12d64f44ffdc3ed3d8f2ba369e`

See [the mutable-prefix reproducer](../scalehls-mutable-prefix-repro-20261212.md) for the compiler miscompilation, native checks, mixed-case RTL co-simulation and their limitations. Full RF RTL and hardware have not been verified. Further review should separate the changes, extend alias/dependency coverage, run the upstream suite, measure effects of skipped optimizations, and validate full RF synthesis and RTL.
