# EuroSAT ResNet-18: 200-image hls4ml C simulation

On 2026-12-14 the existing full-model hls4ml C-simulation executable was launched against the same 200 class-balanced held-out EuroSAT images and FP32 CPU reference logits. The previous 10-image run used 25 selected typedefs set to `fixed<32,12>` with other types unchanged; this job uses that same binary and weights. It is running, not a numerical result. It is host x86 C simulation, not RTL, post-route timing, board inference, or independent dataset accuracy. The sampled 200 images are class-balanced and distinct from the calibration subset, not an iid full test set.

The launch script expects `models/eurosat_resnet18/hls4ml_pool_compiler24/heldout200_precision32_20261214/` on the original experiment PC, alongside `precision32_sample16_20261210/`, and the pre-existing `test_subset.npz` and `test_cpu_outputs.npz`. It checks labels and row IDs, shape, exit code, finite outputs, and writes logits, classification agreement and hashes. NumPy 1.26.4 is required. The binary and source datasets/weights are not all bundled in this branch; this is a reproducibility recipe for the existing workspace, not a self-contained reproduction.

| Item | SHA-256 |
|---|---|
| input NPZ | `81fa3daded30a404e24788c3d9bc57679b3abaadd1ab4aeada24296a50e817c5` |
| FP32 CPU outputs NPZ | `11f81003b0ca0a21ea6a1463914be20dea059ba6f4fe21b79286cb71c66bc51f` |
| C-sim executable | `8e973aece2b93effcd360b03c488ff1cda650c94388ae209225f5342fc5f8f5d` |
| 84-file weight manifest on experiment PC | `823f21dbb304dc7f9bf91aa0899c94b1a294d97c1e37aaa2961e20f7ad1243d3` |

Host runtime is subject to concurrent FPGA synthesis and simulations and is not an agent development time measurement. The initial launch failed before simulation because system Python lacked NumPy; a task-local NumPy wheel was then SHA-256 checked and the job relaunched. No FPGA resources or latency are inferred from this run.
