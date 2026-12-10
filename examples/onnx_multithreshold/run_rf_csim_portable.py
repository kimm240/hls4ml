#!/usr/bin/env python3
"""Run an existing hls4ml Vitis project against NCHW RF input/reference files."""
import argparse
import json
import subprocess
import time
from pathlib import Path
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument('--project', required=True, type=Path, help='existing generated hls4ml project')
parser.add_argument('--inputs', required=True, type=Path, help='text rows, 256 INT8 NCHW values per input')
parser.add_argument('--expected', required=True, type=Path, help='text rows, 11 integer outputs per input')
parser.add_argument('--settings', required=True, type=Path, help='Vitis settings64.sh')
parser.add_argument('--samples', type=int, default=220)
args = parser.parse_args()
p = args.project.resolve()
if args.samples <= 0 or not (p / 'build_prj.tcl').is_file():
    parser.error('positive --samples and a generated Vitis project are required')
raw = np.loadtxt(args.inputs, dtype=np.int32).reshape(-1, 2, 1, 128)
ref = np.loadtxt(args.expected, dtype=np.int64).reshape(-1, 11)
if args.samples > len(raw) or args.samples > len(ref) or raw.min() < -128 or raw.max() > 127:
    parser.error('sample count exceeds inputs/reference or input is outside signed INT8')
raw, ref = raw[:args.samples], ref[:args.samples]
(p / 'tb_data').mkdir(exist_ok=True)
np.savetxt(p / 'tb_data/tb_input_features.dat', raw.transpose(0, 2, 3, 1).reshape(args.samples, -1), fmt='%d')
np.savetxt(p / 'tb_data/tb_output_predictions.dat', ref, fmt='%d')
(p / 'build_opt.tcl').write_text('array set opt { reset 0 csim 1 synth 0 cosim 0 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n')
# Prevent a failed or incomplete run from reusing a prior result.
(p / 'tb_data/csim_results.log').unlink(missing_ok=True)
result = {'status': 'running', 'scope': 'native HLS C simulation, not RTL or dataset accuracy', 'samples': args.samples}
result_path = p / 'portable_csim_result.json'
result_path.write_text(json.dumps(result, indent=2) + '\n')
t = time.monotonic()
with (p / 'portable_csim.log').open('w') as log:
    # Positional arguments avoid shell interpretation of user-provided paths.
    proc = subprocess.run(['bash', '-c', 'source "$1" && ulimit -s unlimited && vitis_hls -f build_prj.tcl',
                           'run-hls', str(args.settings.resolve())], cwd=p, stdout=log, stderr=subprocess.STDOUT)
result.update(exit_code=proc.returncode, wall_seconds=time.monotonic() - t)
try:
    if proc.returncode:
        raise RuntimeError('Vitis HLS C simulation failed')
    actual = np.loadtxt(p / 'tb_data/csim_results.log').reshape(args.samples, 11)
    diff = np.abs(actual - ref)
    result.update(status='completed', matched_values=int(np.count_nonzero(diff == 0)),
                  total_values=int(diff.size), max_abs_error=float(diff.max()))
except Exception as e:
    result.update(status='failed', error=repr(e))
result_path.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
if result['status'] != 'completed' or result['matched_values'] != result['total_values']:
    raise SystemExit(1)
