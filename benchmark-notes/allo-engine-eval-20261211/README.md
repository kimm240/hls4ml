# Allo engine evaluation, in progress

[Allo](https://github.com/cornell-zhang/allo) is an MLIR-based accelerator compiler with a Vitis HLS backend and PyTorch integration. It is a distinct compiler route, not an LLM agent. Checkout: `cd4522690c49caea31ca34b6e1776768470902bb`; clone wall 1.64 s. [Installation documentation](https://cornell-zhang.github.io/allo/setup/index.html) points to `chhzh123/allo:latest` as a prebuilt LLVM environment and separately installs Allo. [Vitis backend documentation](https://cornell-zhang.github.io/allo/backends/vitis.html) describes C++ generation and further simulation/synthesis.

The published latest image manifest as inspected on 2026-12-11 was digest `sha256:0e2bde6dc9e72c287bd31f7d3991c99358c2233197940f0504957a1a02bcec71`, reported compressed size 15,245,063,867 bytes, updated 2025-12-21. An asynchronous pinned-digest Docker pull is running with at least 100 GiB free disk required before starting; the download and unpack can still consume substantial disk. Image/source compatibility has not been established. Follow the repository's AGENTS.md for its build/test instructions; the user has specifically requested Vitis HLS runs for this comparison.

No Allo import, model conversion, HLS code, synthesis, latency or resource result has been verified yet. Track `engines/allo-docker-pull-20261211/{pull.log,status.txt,time.txt}` on the experiment PC. First scheduling attempt did not create the work directory; the second launched the Docker pull. No upstream changes or PR.

## Planned full RF test

`rf_full_model_attempt.py` prepares the same trained FP32 two-block SmallRFResNet checkpoint and existing 220 held-out inputs used by the RF study. It records checkpoint and input hashes, runs the PyTorch reference, attempts Allo's LLVM backend and compares all output scores, then separately attempts Vitis HLS C++ generation even if LLVM conversion fails. Timings and exceptions are saved per stage. Python syntax was checked; the script has not been executed in an Allo environment, and may require fixes when the image is ready.

This model's FP32 graph and weights are related to the same trained model used in the prior FINN/RTL board study, but the latter uses integer quantization; they are not bit-identical deployments. Generated HLS C++ alone would still not prove HLS synthesis or FPGA operation.
