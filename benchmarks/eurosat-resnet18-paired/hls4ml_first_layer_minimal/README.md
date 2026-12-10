# Isolated hls4ml first-layer diagnostic

The original first-layer diagnostic includes a 303 MB generated code header
covering all convolution layers; its GCC process was still compiling after
55 minutes while using about 35 GB RAM. This extraction retains the generated
first-convolution buffer code and first-layer config/weights and omits other
layers. The isolated header is about 53 MB. The diagnostic was launched with
g++ -O0 and a 10 GiB virtual-memory limit; no result is claimed yet.

prepare.py creates the single-image FP32 convolution fixture. Place the
scripts in the original workspace under hls4ml/first_layer_diag and
hls4ml/first_layer_minimal respectively, prepare the fixture, run
prepare_minimal.py, then run.sh. Dependencies include the original generated
hls4ml project, weights, model and Vitis headers; none are bundled. Extraction
depends on specific generated layer names and does not constitute a general
hls4ml fix. The test compares one first-layer fixed-point result with FP32;
it does not validate the complete model.

The isolated GCC -O0 compilation exhausted its 10 GiB virtual-memory limit
after 77.91 seconds and exited 1; no output comparison ran. The failure log
is included. A second compilation using the Vitis clang and a 12 GiB limit
is running; its result is pending. The original larger GCC compile continues
independently, subject to the host-availability guard.
