# EuroSAT ResNet-18: ten-class hls4ml C-simulation run

The prior full-model compiler-generated fixed<24,12> hls4ml C simulation had one real image with CPU and HLS top-1 agreement but substantial logit error. This new run selects the first example of each of the ten classes from the existing class-balanced held-out subset and verifies that the precomputed CPU logits refer to exactly the same row IDs and labels. It runs the existing generated C-simulation executable for all ten images and records per-image errors, class agreement, and predicted labels.

The first launch exited with signal 11 under the host's default stack size. The retry uses `ulimit -s unlimited`, as did the original successful C simulation. The retry was running when this note was written; inspect `models/eurosat_resnet18/hls4ml_pool_compiler24/ten_class_real_retry_20261210/result.json` and `csim.log` on the benchmark host for the current outcome. A running status is not a pass.

This is hls4ml native C simulation of the full 20-convolution model, not RTL, FPGA execution or an estimate of full dataset accuracy. The ten images are class balanced, selected deterministically rather than randomly, and are too few to establish general model accuracy. The executable, generated weights, model and dataset subset are local prerequisites; `run_eurosat_hls10.py` records their expected workspace paths. Wall time under concurrent builds is not agent development time or FPGA inference latency.

## First completed image (run still in progress)

The first output row is available for input subset index 16, dataset row ID 226, label 0. FP32 CPU class is 0; the fixed<24,12> hls4ml C-simulation class is 4, with max absolute logit error 4.86559. This is an intermediate observation on one image, not the outcome or accuracy of the ten-image run. The simulator remains live; the other nine images are pending. The direct executable retry with unlimited stack produced this first output successfully, but this observation alone does not prove the original segmentation fault's cause.

## Precision diagnostic

For the first mismatching image only (subset index 16), a separate diagnostic copies the compiler-generated 24,12 project and changes 25 selected `ap_fixed<24,12>` typedefs to `ap_fixed<32,12>`; all other types are unchanged. It reruns Vitis HLS C simulation with the same input and CPU reference to test whether extra fractional precision improves this case. Inspect `models/eurosat_resnet18/hls4ml_pool_compiler24/precision32_sample16_20261210/result.json` for the actual outcome; it was running when this note was written. This is a manually modified diagnostic, not a compiler-generated precision recommendation, hardware result, or proof of accuracy on other samples. The runner is `experiments/eurosat/run_eurosat_precision32.py` and needs the existing local generated project and ten-image fixtures.

## Second completed image (run still in progress)

The second output row corresponds to subset index 9, label 1. Both FP32 CPU and fixed<24,12> hls4ml C simulation predict class 1; its max absolute logit error is 1.54463. Over the first two selected images only, CPU matches both labels while hls4ml matches one. The other eight results are pending; these partial counts are not the final 10-image result or a dataset accuracy estimate.

### Single-image result and ten-image follow-up

On the first image, FP32 CPU class was 0. The original selected `fixed<24,12>` types produced class 4; replacing 25 typedefs by `fixed<32,12>` while leaving other types unchanged produced class 0. Max/mean absolute logit error changed from 4.86559/1.33475 to 0.00236017/0.00115032. Vitis HLS C simulation completed in 875.82 seconds under shared load. This one-image observation identifies precision as an effective intervention for this example only; it is not RTL validation or a general accuracy result. A separate run of the 32-bit diagnostic on the same 10 class-balanced images has started; it is not yet complete. See `experiments/eurosat/precision32_sample16_result.json` and `run_eurosat_hls10_32.py`.

## Third completed image (run still in progress)

The third output is subset index 2, label 2; both FP32 CPU and the fixed<24,12> hls4ml C simulation predict class 2. Its max absolute logit error is 4.10721. For the first three selected images, CPU matches 3/3 labels and hls4ml 2/3. Seven images remain; these partial counts are not final accuracy. The selected-wider-precision ten-image run also continues independently.

## Fourth baseline result and wider-precision run

The fourth 24-bit output corresponds to subset index 1 and label 3; both FP32 CPU and hls4ml predict class 3, with max absolute logit error 3.18129. Thus the first four labels and CPU predictions are [0,1,2,3], and the 24-bit hls4ml predictions are [4,1,2,3]. Six images remain. The separate selected-32-bit run emitted its first row: CPU and HLS class 0, max error 0.00236017; nine images remain. These partial results are not complete ten-image or dataset accuracy.
