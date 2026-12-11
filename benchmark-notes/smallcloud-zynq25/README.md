# SmallCloudNet Zynq-7020 synthesis queue

The prior serial-convolution / compacted channel-broadcast / AXI memory architecture passed C simulation for one synthetic image and matched the previously recorded hls4ml values (4,096 output values). This is a changed architecture relative to the original generated implementation and the evidence is not full-dataset accuracy, RTL equivalence, synthesis or hardware performance.

A separate synthesis run is queued for xc7z020clg400-1 at 40 ns, after the running RF hls4ml synthesis process completes and at least 38 GiB system memory is available. The queue was triggered on 2026-12-11; no synthesis result is claimed yet. The original process identity and paths are host-specific. The runner requires a completed csynth report in addition to process exit and logs timing separately. See the prior [memory-architecture findings](../) and host `models/smallcloudnet_beavercube/serial_looped_synth_zynq25_20261211.json`.

The previous 8-image precision comparison and CPU agreement are exploratory and use approximate preprocessing; they do not establish general accuracy. This queued implementation uses a single synthetic C-simulation correctness gate, so further real-input and RTL verification remain necessary.
