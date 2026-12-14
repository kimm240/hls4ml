# Same-weight FP32 RF model: ONNX to hls4ml experiment

This experiment uses the same FP32 square-pooling / expanded-dense RF model and weights as the Allo experiment; it is distinct from the quantized integer model run on the board. The 220 inputs and their PyTorch reference were hash-checked, and contain a same-corpus subset rather than a generalization test. The local artifacts and logs are under `/home/user/ai-toolchain-benchmark-20261208/rf/hls4ml_squarepool_fp32_20261214/`; input data and weights are not included in this branch.

## Conversion evidence

- `export_verify.py` exported PyTorch to ONNX opset 13, retaining weights SHA-256 `2771342ee206fab5b9d65dec6ac8e8ffd967cc802b6b0ba58df8d5fc2bb136db`; ONNX CPU top-1 matched the 220 PyTorch inputs and max score difference was 5.7220458984375e-6.
- The raw ONNX failed hls4ml configuration because initializer shape metadata was missing. `metadata_adapt.py` added metadata for 12 initializers without changing their serialized values; ONNX Runtime outputs were bitwise identical for all 2,420 scores.
- QONNX channels-last conversion preserved 220/220 top-1 results, but left an AveragePool in channels-first layout across a reshape. `pool_layout.py` inserted transposes around that pool and used a **local in-process experimental** QONNX AveragePool evaluator; 220-input CPU validation passed with maximum score error 5.7220458984375e-6. This is not upstream QONNX support.
- `gemm_lower.py` lowered ONNX Gemm to MatMul/Add, again retaining 220/220 top-1 and max score error 7.62939453125e-6. The hls4ml-facing input name was changed from reserved `input` to `rf_iq`.
- Conversion exposed two independent issues: a missing `data_unquantized` attribute in optional BN fusion, and a float AveragePool C++ template error. They are maintained separately in [the BN guard branch](https://github.com/kimm240/hls4ml/tree/fix/onnx-unquantized-weight-guard-20261214) and [the Vitis pooling branch](https://github.com/kimm240/hls4ml/tree/fix/vitis-averagepool-float-20261214). This integration branch includes both changes; they are candidate fixes, not PRs.

## Results

The complete hls4ml Vitis-backend code generated and its host C++ simulation ran all 220 inputs. It matched original ONNX top-1 **220/220**, max absolute score error **5.7220458984375e-6**, and matched Allo LLVM top-1 **220/220** with the same maximum score error. PyTorch, ONNX Runtime, Allo LLVM and hls4ml C simulation each matched 63/220 labels on this subset. The hls4ml configuration, conversion, writing, C++ compilation and 220 predictions took 15.76 s wall time in one shared-host run; that is not independent-agent development time, FPGA build time or inference latency.

A separate Vitis HLS synthesis of the hls4ml project is running for `xc7z020clg400-1` at requested 40 ns. **No hls4ml RTL co-simulation, routed resource result or FPGA execution has been established yet.** The Allo 3-input RTL and routed IP results are separate; equal host top-1 does not establish bitwise or cycle-level equality between implementations.

Scripts here use the remote workspace paths and require installed PyTorch, QONNX, ONNX Runtime, hls4ml and Vitis. They record explicit manual graph rewrites and local code fixes: this is an agent-assisted integration result, not evidence that unmodified compiler tools convert the original ONNX end to end without intervention. No PR has been opened.


A separate [initializer-shape lookup candidate](https://github.com/kimm240/hls4ml/tree/fix/onnx-initializer-shape-20261214) reads shapes directly from TensorProto initializers: its focused tests passed 3/3 versus 2 failures on the baseline, and the raw RF model advanced to the independent channels-last requirement. It was developed after the integration run and was not included in that run; the integration run used explicit metadata adaptation instead.

## Matched-input RTL test preparation

The first three input frames and PyTorch reference scores were checked to be bitwise identical to those in the earlier Allo RTL testbench. `prepare_matched3.py` generates an hls4ml testbench using those frames, transposed to the hls4ml NHWC interface, with a 1e-4 absolute score check; `matched3_manifest.json` records input/reference/testbench hashes. Linked against the existing generated host library, this testbench passed all 33 scores.

`launch_cosim_matched3.sh` waits for successful synthesis, then installs the validated testbench in the dedicated build workspace and runs C/RTL co-simulation with a reported Verilog PASS gate. The host test has passed, but **the hls4ml RTL simulation has not started or passed yet**. The paths are specific to the experiment machine and datasets are not included.
