"""Compare 200 held-out CPU QONNX outputs before/after pool rewrite."""
import json, time, traceback
from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx

root = Path(__file__).resolve().parent
out = root / 'finn_perchannel_a7'
start = time.monotonic()
result = {'status': 'started', 'scope': 'CPU QONNX pool rewrite; no RTL or FPGA'}
try:
    data = np.load(root / 'test_subset.npz')
    prior = np.load(out / 'rewrite_200_outputs.npz')
    assert np.array_equal(data['row_ids'], prior['row_ids'])
    assert np.array_equal(data['labels'], prior['labels'])
    before = prior['after']
    assert len(before) == len(data['x']) == 200
    model = ModelWrapper(str(out / 'pool_rewritten.onnx'))
    outputs = []
    for i, x in enumerate(data['x']):
        outputs.append(execute_onnx(model, {model.graph.input[0].name: x[None]})[
            model.graph.output[0].name].reshape(-1))
        if (i + 1) % 10 == 0:
            print('completed', i + 1, 'of', len(data['x']),
                  'elapsed', time.monotonic() - start, flush=True)
    after = np.stack(outputs)
    assert after.shape == before.shape and np.isfinite(after).all()
    labels = data['labels']
    np.savez_compressed(out / 'pool_rewrite_200_outputs.npz',
                        before=before, after=after, row_ids=data['row_ids'], labels=labels)
    result.update(status='completed', samples=len(labels),
                  before_correct=int((before.argmax(1) == labels).sum()),
                  after_correct=int((after.argmax(1) == labels).sum()),
                  top1_agreement=float(np.mean(before.argmax(1) == after.argmax(1))),
                  max_abs_error=float(np.max(np.abs(before - after))),
                  mean_abs_error=float(np.mean(np.abs(before - after))))
except Exception as exc:
    result.update(status='failed', error=str(exc), traceback=traceback.format_exc())
    print(result['traceback'], flush=True)
result['elapsed_seconds'] = time.monotonic() - start
(out / 'pool_rewrite_200_result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2), flush=True)
if result['status'] != 'completed':
    raise SystemExit(1)
