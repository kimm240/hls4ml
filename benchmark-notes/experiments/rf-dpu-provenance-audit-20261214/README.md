# RF DPU artifact audit

The audit checks the integrity and existing compiler/synthesis logs for the RF DPU experiments. All six checks returned true on the experiment PC on 2026-12-14; this is not a DPU inference test.

To rerun, place `audit.py` under `/home/user/ai-toolchain-benchmark-20261208/rf/dpu_evidence_audit_20261214/` and run `python3 audit.py`. The script expects the original experiment PC's `rf/vitis_ai/` and `rf/dpu_synthesis/` artifacts relative to its parent; those artifacts are not all included in this repository. It writes `result.json` beside the script. The xmodel SHA-256 is in the result.

The older compiler reports two DPU subgraphs and CPU pooling; the corresponding xmodel's MD5 matches the compiler output. A separate newer DPU attempt on xc7z020 left 117 unsupported DSP48E2 black boxes, so its utilization report is invalid. The older DPU IP failed decryption in Vivado 2024.2, and a newer compiler rejected its ISA0 target. These observations concern distinct tool/IP generations; they are not proof of DPU board execution, compiled model accuracy, valid device fit, or inference latency. CPU fake-quant accuracy is not compiled-xmodel accuracy.
