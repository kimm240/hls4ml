#!/usr/bin/env python3
"""Read-only provenance audit for the existing RF DPU attempts."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
out = Path(__file__).resolve().parent
compiled = root / "vitis_ai/legacy33_vai13_conv2d_20261211/compiled"
xmodel = compiled / "rf_legacy33.xmodel"
actual = hashlib.md5(xmodel.read_bytes()).hexdigest()
expected = (compiled / "md5sum.txt").read_text().split()[0]
meta = json.loads((compiled / "meta.json").read_text())
log = (compiled.parent / "compiler.log").read_text()
assessment = json.loads((root / "dpu_synthesis/b512_xc7z020_retry_20261211/assessment.json").read_text())
vlog = (root / "dpu_synthesis/dpu33_zynq7_b512_20261211/vivado.log").read_text()
oldcompiler = (root / "vitis_ai/legacy33_zynq7_checked_20261211/compiler.log").read_text()
checks = {
    "xmodel_md5_matches_compiler_output": actual == expected,
    "compiler_reports_two_dpu_subgraphs": "DPU subgraph number 2" in log and len(meta["kernel"]) == 2,
    "compiler_reports_pool_on_cpu": "has been allocated to CPU" in log,
    "newer_dpu_synthesis_unresolved_dsp48e2": assessment["unresolved_blackboxes"] == 117 and assessment["primitive"] == "DSP48E2",
    "older_dpu_vivado_decryption_failure": "Cannot decrypt IEEE-1735 envelope" in vlog and "synth_design failed" in vlog,
    "newer_compiler_rejects_isa0": "XCOM_INVALID_TARGET" in oldcompiler and "DPUCZDX8G_ISA0" in oldcompiler,
}
result = {
    "checks": checks,
    "all_checks_passed": all(checks.values()),
    "xmodel_md5": actual,
    "xmodel_sha256": hashlib.sha256(xmodel.read_bytes()).hexdigest(),
    "target": meta["target"],
    "dpu_kernel_names": meta["kernel"],
    "interpretation": "Compiler artifacts and failures only; no DPU runtime, FPGA fit, numerical equivalence, or latency established.",
    "limitations": "DPU binaries and sources belong to different tool generations; independent fake-quant runs are not proof of compiled-xmodel accuracy.",
}
(out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
raise SystemExit(0 if result["all_checks_passed"] else 1)
