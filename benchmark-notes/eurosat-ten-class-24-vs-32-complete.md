# EuroSAT ResNet-18: 24-bit and selected 32-bit C simulation

Same ten class-balanced held-out EuroSAT images and same trained model/weights; CPU reference is the same for both. These are full-model hls4ml C simulations on the shared host, not RTL/FPGA runs or dataset-level accuracy.

| Configuration | Top-1 agreement with CPU | Correct / 10 | Maximum absolute logit error | Mean absolute logit error | C simulation wall time |
|---|---:|---:|---:|---:|---:|
| fixed<24,12> baseline | 9/10 | 8/10 | 4.865591 | 0.862868 | 7,766.42 s |
| 25 selected typedefs fixed<32,12>, others unchanged | 10/10 | 9/10 | 0.026406 | 0.003841 | 7,629.97 s |
| CPU FP32 reference | — | 9/10 | — | — | not measured in this experiment |

The first 24-bit prediction was class 4 versus CPU class 0; the selected 32-bit configuration agrees with CPU on all 10 inputs. Both CPU and 32-bit simulation classify the ninth sample as class 3 while its label is class 8. The selected widening lowered error on this small set; it is not evidence of universal correctness, dataset accuracy, a hardware speedup, or relative FPGA resource use. C simulation elapsed times on a shared host are not inference latencies.

The complete 32-bit result JSON and 10x10 logits are included. Remote authoritative data: /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/hls4ml_pool_compiler24/ten_class_precision32_20261210/. Remote result JSON SHA-256: 4efd32448a8b2dc42cf89d56425af74bf5f43a7db213f13b4d4095ca5c8082a6; baseline result JSON SHA-256: 2935b4d634dd01dae249899e36b63d617a4001bac09409248d63ff9a395bff18.
