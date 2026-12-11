# Four matched ResNet-50 host C simulations

The fourth paired sample completed. On the same original weights and four COCO128 images, generated hls4ml/Vitis HLS C simulation was compared with the FP32 output for all 1,000 scores per image. Inputs and FP32 reference files were byte-compared for each pair; output hashes and per-image scores are recorded by the audit on the benchmark PC.

| hls4ml variant | FP32 top-1 agreement | FP32 ordered top-5 agreement | Worst absolute score difference over 4 images | Per-image Csim process wall time |
| --- | ---: | ---: | ---: | ---: |
| fixed24 selected typedefs | 4/4 | 0/4 | 1.00962739 | 1657–1757 s |
| wider fixed32 selected typedefs | 4/4 | 4/4 | 0.00609642 | 1537–1707 s |

The 57 selected typedefs differ; the entire design is not uniformly 24-bit or 32-bit. Text result precision is limited. These are four unlabeled exploratory training-subset images with direct resize, not ImageNet classification accuracy. Each process time executes a prebuilt C simulation binary on a shared host and excludes preparation and compilation; these values are not FPGA, RTL, AXI or device latency, and are not agent development time. Measurements occurred in separate runs and are not a controlled host-performance comparison.

Raw data and auditable script: `resnet50_comparison/hls4ml_coco_precision_four_paired_audit_20261211/{run.py,result.json}`; source stage records: `hls4ml_coco4_fixed32_csim_20261211/`, `hls4ml_coco_first_fixed24_compare_20261211/`, `hls4ml_coco4_fixed24_additional_20261211/` on the benchmark PC. No FPGA resource or latency claim and no PR.
