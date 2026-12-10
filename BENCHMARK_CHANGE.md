# ONNX initializer wiring — experimental branch

Graph inputs and initializers are sanitized on creation; this patch also sanitizes references from ONNX nodes so identifiers containing dots or leading digits resolve consistently.

The combined experimental checkout converted and numerically simulated a Conv with such names, but this isolated branch has not yet completed independent regression testing. Sanitized-name collisions require additional investigation. Do not treat this branch as production-ready. No upstream PR has been sent. AI-assisted change, pending human review.

Follow-up: reject input/initializer names that collide after sanitization.
The two focused tests pass in an isolated Python environment, including one
converted C++ simulation; the collision test fails against the preceding
branch commit because it does not raise the explicit error. This check covers
graph inputs and initializers, not all possible intermediate-node name
collisions. Full regressions and synthesis are still pending.
