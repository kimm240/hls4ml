# ResNet-50 Vitis AI calibration and matched CPU comparison

Vitis AI 3.5 calibrated the same torchvision ResNet-50 checkpoint on 32 COCO128 training images and evaluated host fake-quant on 32 different COCO128 images. Inputs are RGB directly resized to 224×224 and ImageNet-normalized; their hashes match the prior FINN CPU comparison. The two image sets have disjoint file hashes. These are not ImageNet-labeled samples, and prediction agreement is not accuracy.

| CPU model comparison on the same 32 evaluation images | Top-1 agreement |
|---|---:|
| Vitis AI fake-quant vs FP32 | 28/32 |
| FINN rewritten QONNX vs FP32 | 27/32 |
| Vitis AI fake-quant vs FINN QONNX | 26/32 |
| All three equal | 25/32 |

Vitis used calibration on 32 COCO images; FINN used 16 augmentations of one bus image. Quantizers, calibration, numeric representations and execution engines differ. These samples cannot establish comparative accuracy or FPGA performance. The Vitis result is PyTorch CPU fake-quant, not execution of the compiled xmodel.

Quantization/evaluation/export/compilation process wall time was 63.08 s on a shared host with a 4 GiB / 2 CPU container cap, excluding image preparation and container startup. The compiler completed in 6.71 s, targeting ZCU104 DPUCZDX8G_ISA1_B4096. The compiled graph reports one DPU, one USER and one CPU partition (186, 1 and 1 operations respectively). This is compilation only; no FPGA run, cycle-accurate DPU latency, RTL equivalence or synthesis is established.

Files: `prepare.py` and `inputs.json` record split and hashes; `evaluate.py` and `result.json` record per-image results and times; `compare_finn.py` and `matched_finn_summary.json` compare matched cases; `quant_info.json`, `compiled_meta.json` and `compile.log` record compiler artifacts. Inputs, model weights, bias-correction binary and 26 MB compiled xmodel are on the remote host, not in this branch. Their SHA-256 hashes include bias correction `091ca75013c63807f8169061ccdb9cc87e749bcbf075bd0f55c094fb692f0d32` and compiled xmodel `0fbd8ef7e5f60e75479b537c7d9f5acc0eb30ccb377a3853b0eb21d9262e49f3`. No PR was sent.

## Matched calibration follow-up

Brevitas used the exact same checkpoint and 32 calibration images as Vitis AI, then evaluated the same 32 distinct inputs. FP32 top-1 agreement was 28/32 for Vitis AI and 25/32 for Brevitas; Vitis and Brevitas agreed on 26/32, with all three agreeing on 24/32. These are CPU fake-quant predictions, not FPGA inference or labeled accuracy, and the quantization algorithms still differ. Brevitas setup, calibration, evaluation and QONNX export took 25.26 s on the shared host; Vitis's 63.08 s also includes its xmodel compilation and ran under a different container CPU limit, so these wall times are not directly comparable tool costs. Brevitas QONNX export succeeded, but conversion to FINN hardware is not established for this new graph. See `run_brevitas_matched_calibration.py`, `brevitas_matched_result.json`, and `matched_vitis_brevitas_summary.json`.

The matched-calibration QONNX conversion initially failed during `AbsorbScalarBiasIntoMultiThreshold` because NumPy float32 was passed to a QONNX attribute setter requiring a Python float. Existing regression tests reproduced 4 failures out of 5 in this environment. [FINN fork fix/multithreshold-float32-bias](https://github.com/kimm240/finn/tree/fix/multithreshold-float32-bias) converts the scalar to a Python float and adds three shape cases; all 8 tests pass, and Black check passes. The ResNet-50 conversion was resumed from the saved tidy-up graph using that patch; streamline, fork, Im2Col and global-pool rewrites completed. On three inputs, the resulting QONNX graph retained Brevitas top-1 but all output scores changed; maximum errors were 0.0651, 0.1115 and 0.0754. FINN hardware operation conversion completed in 209.70 s, producing a 201-node mixed graph; these three samples do not prove accuracy or hardware correctness. See `run_matched_finn_conversion.py`.

The initial conversion failure and resumed intermediate results are in `finn_conversion_initial_failure.json` and `finn_conversion_resume_checkpoint.json`. The final conversion result is `finn_conversion_result.json`; partitioning, specialization and default-folding analytical estimates completed. The FINN estimate is 20,071 BRAM18, 88,732 LUT, 21 DSP, and 3,758,317,705 critical-path cycles at requested 100 MHz. This is a model estimate, not RTL simulation, placed timing or actual resources, and it omits some elementwise arithmetic costs. The BRAM estimate exceeds the ZCU104 part capacity of 624 BRAM18; default SIMD values also require adjustment before code generation. See `finn_matched_partition_estimate.json`, `finn_matched_resource_estimate.json` and `finn_matched_performance_estimate.json`.
