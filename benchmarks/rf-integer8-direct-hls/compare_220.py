from pathlib import Path
import json, subprocess, time, traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx

root = Path('/home/user/ai-toolchain-benchmark-20261208')
out = root / 'rf/direct_integer8_finn_matched_20261210'
result = dict(status='running', scope='220 held-out RF signals, QONNX vs native custom integer C++; not RTL')
path = out / 'native_220_result.json'
path.write_text(json.dumps(result, indent=2))
t = time.monotonic()
try:
    data = np.load(root / 'rf/heldout220.npz')
    scale = json.loads((root / 'rf/finn/rf_integer8_accuracy.json').read_text())['input_scale']
    model = ModelWrapper(str(root / 'rf/finn/rf_integer8_full.onnx'))
    inputs, expected = [], []
    for x in data['x']:
        q = np.clip(np.rint(x[:, None, :] / scale), -128, 127).astype(np.float32)[None]
        inputs.append(q.astype(np.int8).reshape(-1))
        y = execute_onnx(model, {'input': q})['output'].reshape(-1)
        assert len(y) == 11 and np.equal(y, np.rint(y)).all()
        expected.append(y.astype(np.int64))
    input_path, output_path = out / 'native_220_inputs.txt', out / 'native_220_outputs.txt'
    np.savetxt(input_path, np.asarray(inputs), fmt='%d')
    with input_path.open('r') as fin, output_path.open('w') as fout:
        p = subprocess.run([str(out / 'native_batch')], stdin=fin, stdout=fout, cwd=out)
    if p.returncode:
        raise RuntimeError(f'native batch exited {p.returncode}')
    got, ref = np.loadtxt(output_path, dtype=np.int64).reshape(-1,11), np.asarray(expected)
    assert got.shape == ref.shape == (220, 11)
    delta = np.abs(got - ref)
    result.update(status='completed', samples=220, output_values=int(delta.size),
                  mismatched_values=int(np.count_nonzero(delta)), mismatched_samples=int(np.count_nonzero((delta != 0).any(1))),
                  max_abs_error=int(delta.max()), top1_agreement=float((got.argmax(1)==ref.argmax(1)).mean()))
except Exception as exc:
    result.update(status='failed', error=repr(exc), traceback=traceback.format_exc())
result['wall_seconds'] = time.monotonic() - t
path.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
