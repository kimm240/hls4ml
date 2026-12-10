# Constant-buffer read guard experiment

The earlier conservative guard rejected the full RF model first at an affine load of the classifier bias. This revision permits recomputing a direct affine load only when the source is a `hls.dataflow.const_buffer` used exclusively by direct affine loads; unknown aliases, writes, and nonconstant input buffers are not admitted. A constant table test passed 1024/1024 native C++ outputs after perfection and tiling, while a mutable input-buffer read continued to be rejected.

The full RF model still fails guard validation at a later `affine.store` to an 11-element intermediate, so this does not yet restore full-model compatibility. The store is involved in the reduction path and requires dependence and initialization analysis before it can safely pass. This is experimental, tested only on the stated examples, not formal verification or RTL. Previously measured full-model native correctness uses a separate earlier compiler revision.
