# Allo full RF conversion and W6 external-weight trial

## Allo square-pool RF prototype

A previously built PyTorch Conv2D RF rewrite replaced rectangular 1x128 average pooling with 8x8 square pooling and expanded the final dense weights to preserve the real-valued function. On 220 held-out RadioML frames, the square-pool PyTorch model was previously checked against the original rewrite; this is a representation change and remains FP32, unlike the matched integer FPGA paths.

Allo built its LLVM version in 3.90 s and executed 220 cases in 0.327 s on the loaded host. Relative to the PyTorch square-pool model, 220/220 top-1 results matched, maximum absolute difference 5.24521e-6 across 2420 scores. Allo generated 39,314 bytes of HLS C++ in 3.54 s; the image build took 352.86 s, and the entire model wrapper 9.88 s, excluding image build. No independently assigned agent development time was recorded. These durations are shared-host wall times, not FPGA latency.

A self-checking three-input native C++ test against PyTorch passed all 33 scores at absolute tolerance 1e-4. Vitis HLS C simulation and synthesis for xc7z020 at 40 ns are queued; native execution is not an HLS simulation, RTL, resource, or board result. Local evidence: `engines/allo-rf-squarepool-20261212/result.json` and `engines/allo-rf-squarepool-hls-20261212/`.

An experimental rectangular pooling frontend change was separately attempted for the Conv2D rewrite without square-pooling expansion. Initial focused tests found three failures due to a missing kernel schedule registration, and four unsupported-option checks passed. The registration was added and a retry is queued after the active large RTL job. No success is claimed for this patch yet.

## FINN W6 external weights: one node

One actual W6/A8 Requant graph MVAU using a direct external weight stream completed Vitis HLS synthesis in 51.98 s and prepared an XSim library in 3.83 s. Simulation then failed at library load: `libxv_simulator_kernel.so` was not on the runtime library path. The file exists in the Vivado installation; a separate retry was queued with its library directory configured. There is no RTL output verdict, DDR/AXI transfer, full-model latency or physical fit result yet. Local evidence: `resnet50_comparison/finn/w6_requant_external_mvau_rtlsim_20261212/result.json`.

A separate one-input W4 PyTorch/QONNX diagnostic gave top-1 706 vs 791 with MKLDNN either enabled or disabled. First-activation differing elements fell from two to one when disabled, but both backends retained a one-step difference. This does not prove the sole root cause or describe all inputs. Local evidence: `resnet50_comparison/finn/quant4_backend_rounding_probe_20261212/result.json`.

The XSim shared-library dependency preflight was subsequently repeated with `LD_LIBRARY_PATH=/tools/Xilinx/Vivado/2024.2/lib/lnx64.o`; `ldd` reported no missing dependencies for `libxv_simulator_kernel.so`. This establishes loader dependency resolution, not a successful simulator run. The full stitched RTL job was already running with the earlier environment when this was discovered; its launcher was fixed for a future retry, and the separate external-node retry uses the corrected environment.

The Allo square-pool HLS launcher initially failed before launching the tool because the Xilinx setup script referenced an unset variable under shell `set -u`. The retry disables nounset while sourcing the vendor setup and is queued. Neither failure is reported as a synthesis or simulation result.

## 2026-12-14: W6 external-weight node RTL retry

After the remote PC restarted, a separate retry with the Vivado runtime library path set completed. For one position of `MVAU_hls_1` from the W6/A8 Requant graph, RTL XSim matched the generic behavioral reference on **64/64** output values and reported **4,104 cycles**; the analytical node estimate was 4,096 cycles. This uses direct weight streaming and does not include DDR, AXI, DMA, arbitration, host transfer, the rest of the graph, physical timing or device fit. Only one position of one input was tested.

Vitis HLS 2024.2 reported 15,334 LUT, 5,570 FF, 0 DSP and 0 BRAM18 for that standalone external-stream IP on xczu7ev at requested 10 ns. These are standalone pre-route HLS estimates without external memory infrastructure, not whole-model physical resources. Code generation took 0.143 s, HLS synthesis 52.35 s, RTL preparation 3.89 s and the RTL execution wrapper 0.756 s; shared-host wall time is not device latency or agent development time. Raw evidence on the experiment PC: `resnet50_comparison/finn/w6_requant_external_mvau_rtlsim_20261214/result.json` and the generated `MVAU_hls_1_csynth.rpt`.

## Same W6 node: embedded versus external weights

Using the same input, weights, target xczu7ev and requested 10 ns, the same `MVAU_hls_1` was synthesized and simulated in `internal_embedded` and `external` modes. The two saved input, expected and actual arrays are pairwise identical; both versions matched 64/64 generic reference outputs for one spatial position and took 4104 RTL cycles.

| Weight mode | HLS estimate LUT | FF | DSP | BRAM18 | HLS synthesis wrapper |
|---|---:|---:|---:|---:|---:|
| Internal embedded | 15,338 | 5,562 | 0 | 2 | 57.04 s |
| External direct stream | 15,334 | 5,570 | 0 | 0 | 52.35 s |

Standalone pre-route HLS estimates, not routed resources. External data was directly driven in RTL; no DDR, AXI, DMA, buffering, arbitration or host transfer is included. Embedded mode is not FINN's separate internal-decoupled streamer implementation. One node/position cannot determine full-model fit, bandwidth, throughput or latency. The embedded retry launcher used a 12 GiB per-process address cap even though a copied limitation string in its result says 6 GiB. Raw evidence: `resnet50_comparison/finn/w6_requant_{embedded,external}_mvau_rtlsim_20261214/`.
