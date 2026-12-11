# RF HLS resource indexing check

The [checker](check_rf_resource_indexing.py) models the index updates in the
generated project's convolution and dense Resource kernels. It reads the
generated config and fill-buffer code, verifies the expected dimensions and
reuse factors, and records source hashes in its local JSON output.

| Operation | Generated input-buffer assignments checked | Unique output/input weight pairs checked |
|---|---:|---:|
| First convolution | 768 | 48 |
| Each of four later convolutions | 3,072 | 192 |
| Dense | N/A | 11,264 |

All checks passed, including convolution padding. Combined with the separate
elementwise weight-layout check, this supports the intended index mapping.
The checker manually models the C++ loops and checks selected source
fragments; it is not a formal proof that the C++ executes exactly as modeled,
nor a proof of the full model, arithmetic casts, threshold or RTL behavior.
It requires the generated local project.
