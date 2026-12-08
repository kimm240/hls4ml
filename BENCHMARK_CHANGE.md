# ONNX initializer wiring — experimental branch

Graph inputs and initializers are sanitized on creation; this patch also sanitizes references from ONNX nodes so identifiers containing dots or leading digits resolve consistently.

The combined experimental checkout converted and numerically simulated a Conv with such names, but this isolated branch has not yet completed independent regression testing. Sanitized-name collisions require additional investigation. Do not treat this branch as production-ready. No upstream PR has been sent. AI-assisted change, pending human review.
