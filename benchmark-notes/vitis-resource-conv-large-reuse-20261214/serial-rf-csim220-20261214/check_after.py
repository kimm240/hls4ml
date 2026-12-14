from pathlib import Path
import hashlib,json,time,os,numpy as np
p=Path(__file__).resolve().parent
origin=p.parent/'hls4ml_resource_rf_serial_relu_20261214'
while (p/'status.txt').read_text().strip()=='running':
 if not Path('/proc/399977').exists(): raise SystemExit('launcher missing before completion')
 time.sleep(15)
status=(p/'status.txt').read_text().strip()
if status!='tool_completed_needs_score_check': raise SystemExit('tool state: '+status)
got=np.loadtxt(p/'tb_data/csim_results.log',dtype=np.float64)
ref=np.loadtxt(p/'tb_data/tb_output_predictions.dat',dtype=np.float64)
onnx=np.load(p.parent/'onnx_outputs.npy').reshape(220,11)
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
a={str(f.relative_to(p/'firmware')):sha(f) for f in (p/'firmware').rglob('*') if f.is_file() and f.suffix not in ('.so','.o')}
b={str(f.relative_to(origin/'firmware')):sha(f) for f in (origin/'firmware').rglob('*') if f.is_file() and f.suffix not in ('.so','.o')}
assert got.shape==ref.shape==(220,11) and np.isfinite(got).all()
d=np.abs(got-ref)
r={'scope':'fresh HLS C simulation; printed decimal outputs; not RTL or FPGA','samples':220,'scores':int(got.size),'max_abs_error_to_host_scores':float(d.max()),'scores_within_1e-4':int((d<=1e-4).sum()),'top1_matches_onnx':int((got.argmax(1)==onnx.argmax(1)).sum()),'firmware_identical_to_queued':a==b,'firmware_files':len(a),'unsupported_option_error_in_log':'Unknown option' in (p/'csim.log').read_text(),'tcl_sha256':sha(p/'build_prj.tcl')}
r['passed']=r['scores_within_1e-4']==2420 and r['top1_matches_onnx']==220 and r['firmware_identical_to_queued'] and not r['unsupported_option_error_in_log']
(p/'checked.json').write_text(json.dumps(r,indent=2)+'\n'); print(json.dumps(r,indent=2));raise SystemExit(0 if r['passed'] else 1)
