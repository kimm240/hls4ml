# Inputless precision inference — experimental branch

The precision inference pass previously called `get_input_variable()` before checking whether a node has inputs. Inputless constants can therefore raise an index error. This branch guards the lookup and retains normal precision inference.

Validation: four focused tests passed on this branch, including a small ONNX Add conversion and C prediction. The two inputless-node tests fail on the baseline; the ONNX integration test also passes on baseline and therefore does not independently demonstrate this particular bug. Full test suite and pre-commit have not run. No upstream PR has been sent. AI-assisted change, pending human review.
