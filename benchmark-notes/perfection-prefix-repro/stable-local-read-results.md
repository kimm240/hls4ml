# Stable local buffer read experiment

For direct `hls.dataflow.buffer` reads, this experimental guard permits recomputation only if all uses are direct affine loads or stores, every store occurs in an earlier sequential affine-loop nest in the same surrounding block, and no store occurs inside the band. Unknown aliases or other users are rejected. Constant-buffer handling remains separately constrained. This is a conservative prototype, not a complete alias, concurrency, or dependence proof.

The stable local buffer example passed 1024/1024 native C++ outputs after perfection and tiling. The separate example that stores to the same buffer inside the candidate band was rejected with a nonzero compiler exit. These are targeted small examples; full regression and RTL remain open.

The same RF model with an equivalent classifier loop interchange is undergoing guarded compilation using this revision. Its numerical equivalence must be validated against the reference before any HLS synthesis. The earlier full model's existing queue uses a different compiler revision and generated artifact.

Two additional direct pass tests confirm conservative rejection with nonzero exit when the local buffer has a later store (`later-write.mlir`) or an otherwise unused `memref.cast` alias (`alias.mlir`). Rejecting a later sequential store is over-conservative in some cases. These checks do not establish general concurrency safety or cover all MLIR operations.

## Full RF native result

The complete same-model, same-weight RF graph with the classifier loop order interchanged compiled through this guarded experimental revision. Optimizer wall time was 160.91 s and generated native C++ compilation 29.68 s on the shared host. The generated full model matched 2420/2420 integer logits for 220 RadioML dataset inputs and 352/352 for 32 synthetic edge inputs. This is sample-based native C++ correctness, not a formal or RTL proof and not a resource/latency measurement. The unmodified classifier loop order remains rejected by the conservative guard. The existing HLS/implementation queue targets the separate earlier verified artifact, not this reordered revision.

SHA-256 hashes of the generated source, native binary, frontend and both paired input/reference sets are recorded in `full-rf-artifact-sha256.txt`. HLS C simulation, synthesis and five-input RTL co-simulation for the reordered graph are queued behind the earlier artifact's implementation and the same 38 GiB available-memory threshold. The included queue script records current absolute paths and a current process ID, so adapt those for replay; it is an audit artifact, not a portable launcher. No HLS resource or latency result is available yet.
