# QONNX redundant ONNX value-info reproduction and proposed patch

The ONNX checker accepts a graph whose input/output ValueInfo is repeated
identically in graph.value_info. The QONNX checkout at
`4c1f9b4452bb90e743f3bd7e182603fa5096af06` rejected that graph during
ModelWrapper initialization with `Multiple ValueInfoProto`. This is the
same kind of duplicate metadata created by ONNX extraction in this YOLO
experiment.

The [patch](qonnx-redundant-valueinfo.patch) removes only value_info entries
that are equal as protobuf messages to a graph input or output descriptor.
Conflicting same-name metadata is left for the existing ambiguity check to
reject. The fix is experimental and resides in a separate local QONNX
worktree; it is recorded here because a `kimm240/qonnx` fork was not
accessible through the connected GitHub app. It has not been pushed to a
QONNX fork or proposed upstream.

Validation:

- Before the patch, the new minimal valid-ONNX test failed and the
  conflicting-metadata test passed.
- After the patch, the three new tests plus eight existing ModelWrapper tests
  passed (11 total). The tests include a small Conv channels-last
  transformation and its CPU output comparison.
- The unmodified extracted YOLO raw-head graph loaded with ModelWrapper;
  four duplicate port descriptors were removed and its input/output shapes
  were preserved.
- All pre-commit hooks passed for the new test file. Hooks other than isort
  and black passed for the source file; those formatters were skipped there
  after an initial run reformatted large unrelated portions. Black also
  requested reformatting of the unchanged upstream source at this checkout.
  Full pre-commit compliance remains unresolved.

The concurrent full YOLO channels-last run uses the separately deduplicated
model, not this patch. Its result and full-model HLS conversion remain pending.
