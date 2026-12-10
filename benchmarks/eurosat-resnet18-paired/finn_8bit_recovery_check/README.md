# Eight-bit generated graph recovery check

After a path error overwrote the earlier generated 8-bit converted graph,
the same pre-hardware 8-bit pool-rewritten graph was independently converted
again in an isolated directory using the existing base FINN source. The
overwritten current artifact came from a conversion using the local Im2Col
worktree. The two current artifacts have the same 115 nodes in the same
order, matching node names, operators, domains, attributes, and graph
connections after canonicalizing generated tensor names. Their initializers'
names and value hashes also match. The unnormalized comparison reports
changes caused by temporary tensor names.

This comparison does not compare the deleted pre-overwrite bytes, tensor
datatype/shape annotations, complete ONNX metadata, or numerical execution.
It is structural evidence about the two regenerated graphs, not proof of
equivalence to the original artifact. The earlier build's output reports
remain preserved and the active builds had already read their source graph.

The converter script writes under recovery_check and uses the original
workspace and FINN environment; input models are not bundled. Both
comparisons and results are included.
