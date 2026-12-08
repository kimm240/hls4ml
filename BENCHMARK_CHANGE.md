# ONNX ReduceMean for 1-D global pooling — experimental branch

Adds a bounded mapping of static spatial ReduceMean on channels-last rank-3 tensors to GlobalAveragePooling1D, supporting keepdims and negative axes. Other axes and dynamically provided axes are explicitly rejected.

Five focused handler tests pass independently. In a combined checkout with separate fixes and model-specific ONNX layout rewriting, a small RF ResNet completed C simulation and agreed with the FP32 model on 219/220 held-out classifications. This is not proof that arbitrary ONNX graphs work. The isolated branch lacks an end-to-end regression, and full suite, synthesis, and pre-commit have not been run for this change. No upstream PR has been sent. AI-assisted change, pending human review.
