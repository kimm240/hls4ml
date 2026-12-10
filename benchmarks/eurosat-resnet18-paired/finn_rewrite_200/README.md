The script uses the existing remote experiment directory as its working root:
place it at models/eurosat_resnet18/evaluate_perchannel_rewritten.py, beside
test_subset.npz and finn_perchannel/. Model artifacts and the dataset are not
bundled. The input subset and model preparation are described in the parent
benchmark directory. The report's raw output NPZ exists in the remote
experiment but is not committed here. See the JSON result for numeric data.
This is CPU QONNX graph validation, not FPGA or post-pooling validation.
