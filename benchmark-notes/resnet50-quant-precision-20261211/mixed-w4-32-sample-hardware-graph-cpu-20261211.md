# Mixed-W4 FINN generic hardware graph: 32-input CPU check

The mixed internal-W4 / endpoint-W8 / A8 ResNet-50 has now been checked on the same 32 unlabeled COCO inputs using CPU execution of its pre-hardware QONNX and unspecialized FINN hardware-operator graph. All 32,000 scores match exactly between those two graph stages; their top-1 indices match 32/32. Compared with the original Brevitas model, the hardware graph matches top-1 on 31/32 images, and the maximum absolute score difference over the 32 images is 0.31415034. The difference already observed around export and upstream transformations is still unresolved.

These are CPU implementations of the graph operators and do not validate generated RTL, DMA/AXI integration, FPGA resources or device latency. They are not labeled ImageNet accuracy, and the input transpose remains CPU side. W6 testing continues sequentially.

The initial wrapper attempt failed before running any model because it expected the input archive to contain 32 rows; the archive contains 32 evaluation plus 32 calibration inputs. The retry selects the first 32 and retains the original failure logs. The per-image output comparison, input hashes, scripts and timings are available on the benchmark machine in `resnet50_comparison/finn/mixedpc_32_hardware_cpu_validation_20261211/`. No PR.
