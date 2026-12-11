# Allo engine evaluation, in progress

[Allo](https://github.com/cornell-zhang/allo) is an MLIR-based accelerator compiler with a Vitis HLS backend and PyTorch integration. It is a distinct compiler route, not an LLM agent. Checkout: `cd4522690c49caea31ca34b6e1776768470902bb`; clone wall 1.64 s. [Installation documentation](https://cornell-zhang.github.io/allo/setup/index.html) points to `chhzh123/allo:latest` as a prebuilt LLVM environment and separately installs Allo. [Vitis backend documentation](https://cornell-zhang.github.io/allo/backends/vitis.html) describes C++ generation and further simulation/synthesis.

The published latest image manifest as inspected on 2026-12-11 was digest `sha256:0e2bde6dc9e72c287bd31f7d3991c99358c2233197940f0504957a1a02bcec71`, reported compressed size 15,245,063,867 bytes, updated 2025-12-21. An asynchronous pinned-digest Docker pull is running with at least 100 GiB free disk required before starting; the download and unpack can still consume substantial disk. Image/source compatibility has not been established. Follow the repository's AGENTS.md for its build/test instructions; the user has specifically requested Vitis HLS runs for this comparison.

No Allo import, model conversion, HLS code, synthesis, latency or resource result has been verified yet. Track `engines/allo-docker-pull-20261211/{pull.log,status.txt,time.txt}` on the experiment PC. First scheduling attempt did not create the work directory; the second launched the Docker pull. No upstream changes or PR.

## Planned full RF test

`rf_full_model_attempt.py` prepares the same trained FP32 two-block SmallRFResNet checkpoint and existing 220 held-out inputs used by the RF study. It records checkpoint and input hashes, runs the PyTorch reference, attempts Allo's LLVM backend and compares all output scores, then separately attempts Vitis HLS C++ generation even if LLVM conversion fails. Timings and exceptions are saved per stage. Python syntax was checked; the script has not been executed in an Allo environment, and may require fixes when the image is ready.

This model's FP32 graph and weights are related to the same trained model used in the prior FINN/RTL board study, but the latter uses integer quantization; they are not bit-identical deployments. Generated HLS C++ alone would still not prove HLS synthesis or FPGA operation.

## Equivalent Conv2d frontend alternative

The current checkout's `TorchBuilder.build_call_module` lists Conv2d but not Conv1d; its method builder also has no `mean` handler. This static inspection suggests the original RF model may fail conversion, but an actual Allo invocation remains necessary.

As a separately identified alternative, the five Conv1d kernels were reshaped to height-1 Conv2d with the same weights, and time-axis mean became `AvgPool2d((1,128))`; ReLUs are modules and the input has an extra singleton dimension. On the same 220 held-out RF samples, PyTorch FP32 outputs agreed in top-1 for 220/220; maximum absolute logit difference was 3.8147e-6 and mean 4.2185e-7. Original and rewritten models each classified 63/220 correctly on this small same-corpus sample. This is a CPU equivalence test, not an Allo or FPGA result. The first launch could not import PyTorch; a retry with the existing PyTorch path completed.

A static limitation remains: Allo's current average-pool library implementation uses a square scalar kernel and stride, whereas the equivalent model uses a rectangular (1,128) pool. Therefore its conversion is unproven and may require a compiler change. The rewritten attempt and source model are `rf_conv2d_attempt.py` and `rf_rewrite_model.py`; they have only been syntax-checked. Source checkpoint, rewritten weights and dataset are on the experiment PC and are not distributed here.

The equivalent FP32 Conv2d model was also exported to ONNX opset 17 and passed ONNX checker. ONNX Runtime matched its PyTorch rewrite top-1 for 220/220 frames (2,420 logits), with maximum absolute difference 3.8147e-6 and mean 3.0529e-7. This is CPU numerical validation, not a demonstration that Allo can import this graph or an FPGA implementation. The graph has five Conv, five Relu, two Add, AveragePool, Reshape and Gemm operations; its ONNX hash is recorded in `rf_conv2d_onnx_verify.json`. The model, weights and dataset remain on the experiment PC.
