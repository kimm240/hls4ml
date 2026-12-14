# Matched integer RF full-model HLS synthesis retry

The existing hls4ml-generated RF model uses the same integer reference and weights as the FINN/direct-HLS/direct-RTL board comparison, with an agent-specialized static-transpose implementation. Its earlier HLS C simulation matched all 2,420 QONNX output values for 220 inputs; host C simulation is not RTL verification or board execution.

The 2026-12-11 synthesis record reports `paused_memory` and an old PID, but that process is no longer present. Its log stops while generating the `multithreshold` RTL module and does not establish completion or the reason the process disappeared. Previous generated artifacts are preserved.

A separate copy is queued on the experiment PC in `rf/hls4ml_rf_static_integer_retry_20261214/` to synthesize on xc7z020-clg400-1, requested 40 ns, Vitis HLS 2024.2. It waits for the active FP32 resource-strategy RF retry to terminate; this matched-integer job is next in the queue. If an earlier launcher disappears without a terminal state, the queue stops for investigation. The job checks available memory >=42 GiB and free disk >=50 GiB and applies a 32 GiB virtual-memory limit; it may still run out of memory. No resource, timing, RTL simulation or board result is available for this retry.

Copied top-level `firmware/rfint.cpp` SHA-256: `95f24fdc425f451183b8a549cea145d690b738c68505ad47babb31c093a3df6a`. Copied `firmware/parameters.h` SHA-256: `683f960100169a158b038a697552ddce2817990ad5649addc6bb44ec38f1b791`. Original 220-input result and interrupted logs: `rf/hls4ml_rf_static_transpose_20261211/{csim_result.json,build.log,guarded_build_status.json}`. The separately narrowed-accumulator 4,400-frame host result must not be automatically attributed to this specific synthesis copy without checking source identity.

## Conditional full-model RTL co-simulation

A separate queue waits for this integer model's synthesis to succeed and for the later serial-ReLU synthesis to finish, then checks memory/disk headroom and runs full-model XSim co-simulation for the first three existing RF inputs. It requires both the HLS co-simulation PASS verdict and an exact 33-score match to the saved QONNX reference; synthesis failure causes it to skip. The test temporarily substitutes three input/reference lines and restores the original 220-input files and synthesis options on normal shell exit. The setup script uses experiment-PC paths and live PID checks, so it is not portable or restart-safe without editing. The job is queued, with no RTL result yet. [Queue script](rf-static-integer-cosim3-20261214.sh).

A subsequent SHA-256 audit compared the previous 220-input HLS C-simulation project with this queued synthesis copy: all 125 firmware files matched, and both the input and reference text files matched. [File-by-file manifest](rf-static-integer-source-identity-20261214.json). This establishes file identity at audit time, not RTL correctness or physical inference.
