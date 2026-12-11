import json
from pathlib import Path
import subprocess
import sys


SOURCE = Path(__file__).with_name("queue_verified_hls_graph.py").read_text()


def prepare(tmp_path, config_state, verification_state):
    root = tmp_path / "bench"
    p = root / "yolo" / "case"
    p.mkdir(parents=True)
    timing = root / "timing"
    timing.mkdir()
    script = p / "queue_verified_hls_graph.py"
    # Avoid waiting for real memory and running the heavy workload in this test.
    script.write_text(SOURCE.replace("threshold=20*1024*1024", "threshold=0"))
    (p / "forkfixed_hls_config_queue.json").write_text(json.dumps({"state": config_state}))
    (p / "channels_last_forkfixed_qonnx_result.json").write_text(json.dumps({"state": verification_state}))
    (timing / "timed_stage.py").write_text("from pathlib import Path; Path(__file__).with_name('started').touch()")
    result = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=5)
    status = json.loads((p / "verified_hls_graph_queue.json").read_text())
    return result, status, timing / "started"


def test_queue_does_not_run_when_config_fails(tmp_path):
    result, status, marker = prepare(tmp_path, "failed", "completed")
    assert result.returncode != 0
    assert status["state"] == "not_started"
    assert not marker.exists()


def test_queue_does_not_run_when_verification_fails(tmp_path):
    result, status, marker = prepare(tmp_path, "completed", "mismatch")
    assert result.returncode != 0
    assert status["state"] == "not_started"
    assert not marker.exists()


def test_queue_runs_stage_only_after_both_pass(tmp_path):
    result, status, marker = prepare(tmp_path, "completed", "completed")
    assert result.returncode == 0, result.stderr
    assert status["state"] == "completed"
    assert marker.exists()
