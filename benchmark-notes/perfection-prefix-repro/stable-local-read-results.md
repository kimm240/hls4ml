# Stable local buffer read experiment

For direct `hls.dataflow.buffer` reads, this experimental guard permits recomputation only if all uses are direct affine loads or stores, every store occurs in an earlier sequential affine-loop nest in the same surrounding block, and no store occurs inside the band. Unknown aliases or other users are rejected. Constant-buffer handling remains separately constrained. This is a conservative prototype, not a complete alias, concurrency, or dependence proof.

The stable local buffer example passed 1024/1024 native C++ outputs after perfection and tiling. The separate example that stores to the same buffer inside the candidate band was rejected with a nonzero compiler exit. These are targeted small examples; full regression and RTL remain open.

The same RF model with an equivalent classifier loop interchange is undergoing guarded compilation using this revision. Its numerical equivalence must be validated against the reference before any HLS synthesis. The earlier full model's existing queue uses a different compiler revision and generated artifact.

Two additional direct pass tests confirm conservative rejection with nonzero exit when the local buffer has a later store (`later-write.mlir`) or an otherwise unused `memref.cast` alias (`alias.mlir`). Rejecting a later sequential store is over-conservative in some cases. These checks do not establish general concurrency safety or cover all MLIR operations.
