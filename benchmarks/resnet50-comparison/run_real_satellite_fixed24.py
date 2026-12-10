from pathlib import Path
import json, subprocess, time
import numpy as np
import onnxruntime as ort
import torch
import torch.nn.functional as F

root = Path('/home/user/ai-toolchain-benchmark-20261208')
project = root / 'resnet50_comparison/hls4ml_fixed_names/generated_compact_fixed24'
out = root / 'resnet50_comparison/hls4ml_real_satellite_fixed24_20261210'
out.mkdir(exist_ok=False)
(out / 'tb_data').mkdir()
(out / 'weights').symlink_to(project / 'firmware/weights')
(out / 'csim.exe').symlink_to(project / 'resnet50_prj/solution1/csim/build/csim.exe')
img = np.load(root / 'models/smallcloudnet_beavercube/cloudsen_real_batch_32.npz')['input'][2:3]
torch.set_num_threads(2)
img = F.interpolate(torch.from_numpy(img), size=(224, 224), mode='bilinear', align_corners=False).numpy()
mean = np.array([0.485, 0.456, 0.406], np.float32).reshape(1,3,1,1)
std = np.array([0.229, 0.224, 0.225], np.float32).reshape(1,3,1,1)
x = ((img - mean) / std).astype(np.float32)
session = ort.InferenceSession(str(root / 'resnet50_comparison/resnet50_imagenet_v2.onnx'), providers=['CPUExecutionProvider'])
ref = session.run(None, {session.get_inputs()[0].name: x})[0]
for name, value in [('tb_input_features.dat', x), ('tb_output_predictions.dat', ref)]:
    np.savetxt(out / 'tb_data' / name, value.reshape(1, -1), fmt='%.9g')
record = dict(status='running', scope='one exploratory satellite patch, ImageNet ResNet-50 OOD; C simulation, not FPGA',
              input_preprocess='CloudSEN12 exploratory RGB 32x32 -> bilinear 224x224 -> ImageNet mean/std',
              source_sample_index=2)
(out / 'result.json').write_text(json.dumps(record, indent=2))
t = time.monotonic()
with (out / 'csim.log').open('w') as log:
    proc = subprocess.run(['bash', '-c', 'source /tools/Xilinx/Vitis/2024.2/settings64.sh; ulimit -s unlimited; ./csim.exe'], cwd=out, stdout=log, stderr=subprocess.STDOUT)
record.update(exit_code=proc.returncode, wall_seconds=time.monotonic()-t)
try:
    if proc.returncode:
        raise RuntimeError('C simulation failed')
    got = np.loadtxt(out / 'tb_data/csim_results.log').reshape(ref.shape)
    record.update(status='completed', cpu_class=int(ref.argmax()), hls_class=int(got.argmax()),
                  max_abs_error=float(np.max(np.abs(got-ref))), mean_abs_error=float(np.mean(np.abs(got-ref))))
except Exception as exc:
    record.update(status='failed', error=repr(exc))
(out / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
