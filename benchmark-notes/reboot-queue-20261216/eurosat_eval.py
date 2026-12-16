#!/usr/bin/env python3
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
import numpy as np

out = Path(__file__).resolve().parent
root = out.parent.parent
base = out.parent / "precision32_sample16_20261210"
record = {
    "status": "preparing",
    "scope": "200 held-out class-balanced EuroSAT images, full-model hls4ml C simulation on x86; not RTL, hardware inference, or independent dataset accuracy",
    "precision": "25 selected typedefs fixed<32,12>; others unchanged",
    "start_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
}
def save():
    (out / "result.json").write_text(json.dumps(record, indent=2) + "\n")
def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()
save()
try:
    test = root / "test_subset.npz"
    cpu = root / "test_cpu_outputs.npz"
    binary = base / "eurosat_resnet18_prj/solution1/csim/build/csim.exe"
    with np.load(test) as ds, np.load(cpu) as ref:
        if not np.array_equal(ds["labels"], ref["labels"]) or not np.array_equal(ds["row_ids"], ref["row_ids"]):
            raise ValueError("CPU and input row mismatch")
        inputs, labels, row_ids, expected = ds["x"], ds["labels"], ds["row_ids"], ref["logits"]
        if inputs.shape != (200, 3, 224, 224) or expected.shape != (200, 10):
            raise ValueError("unexpected input or output shape")
        (out / "tb_data").mkdir(exist_ok=False)
        np.savetxt(out / "tb_data/tb_input_features.dat", inputs.reshape(200, -1), fmt="%.9g")
        np.savetxt(out / "tb_data/tb_output_predictions.dat", expected, fmt="%.9g")
        (out / "weights").symlink_to(base / "firmware/weights", target_is_directory=True)
        record.update(status="running", pid=os.getpid(), test_sha256=sha(test), cpu_outputs_sha256=sha(cpu),
                      csim_binary_sha256=sha(binary), samples=200)
        save()
        start = time.monotonic()
        with (out / "csim.log").open("w") as log:
            proc = subprocess.run(["bash", "-c", "ulimit -s unlimited; exec \"$1\"", "run-csim", str(binary)],
                                  cwd=out, stdout=log, stderr=subprocess.STDOUT)
        record.update(exit_code=proc.returncode, simulation_wall_seconds=time.monotonic()-start)
        if proc.returncode:
            raise RuntimeError("C simulation executable failed")
        got = np.loadtxt(out / "tb_data/csim_results.log").reshape(200, 10)
        if not np.isfinite(got).all():
            raise ValueError("nonfinite output")
        pred, cpu_pred = got.argmax(axis=1), expected.argmax(axis=1)
        diff = np.abs(got-expected)
        np.savez_compressed(out / "outputs.npz", row_ids=row_ids, labels=labels, hls_logits=got,
                            cpu_logits=expected, hls_class=pred, cpu_class=cpu_pred)
        record.update(status="completed", hls_correct=int((pred==labels).sum()),
                      cpu_correct=int((cpu_pred==labels).sum()), top1_agrees_with_cpu=int((pred==cpu_pred).sum()),
                      max_abs_logit_error=float(diff.max()), mean_abs_logit_error=float(diff.mean()),
                      outputs_sha256=sha(out / "outputs.npz"))
except Exception as e:
    record.update(status="failed", error=repr(e))
finally:
    record["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    save()
