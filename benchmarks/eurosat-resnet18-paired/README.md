# EuroSAT ResNet-18 paired model comparison

[Accuracy and limitations](ACCURACY_COMPARISON.md)

The same cm93/resnet18-eurosat model checkpoint and deterministic class-balanced 100 validation / 200 test image selection are used for initial CPU FP32 and CPU fake-quant comparisons. See dataset_evaluation.json for sample row IDs, preprocessing and hashes. Download model from https://huggingface.co/cm93/resnet18-eurosat and validation/test files from https://huggingface.co/datasets/cm93/eurosat; verify the hashes in dataset_evaluation.json and dataset_sha256.txt. Large datasets, checkpoint, outputs and generated hardware are not committed.

Run prepare_eurosat_eval.py with Python, numpy, pyarrow, Pillow and onnxruntime after providing model.onnx and config.json. The ONNX file was exported from the pretrained safetensors checkpoint using torchvision ResNet18 with ten classes; the original export script is included. Vitis AI requires the Vitis AI PyTorch container; FINN code requires compatible PyTorch/Brevitas/QONNX. Scripts record exact row IDs and numerical comparisons; hardware tool versions and paths may require adaptation. The checked-in results are initial smoke evidence and not representative full-test-set accuracy.

The DPU compiler produced one DPU partition plus USER input quantization and CPU output dequantization; partition_analysis JSON records operators. No DPU execution or latency is claimed. FINN hardware build and RTL verification were not completed when this record was created. CPU fake-quant paths use different quantization implementations; this table does not isolate a single cause of accuracy differences.
