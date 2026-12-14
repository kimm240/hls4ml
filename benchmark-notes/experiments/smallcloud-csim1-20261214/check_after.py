from pathlib import Path
import hashlib,json,time,math
p=Path(__file__).resolve().parent; origin=p.parent/'hls4ml_serial_zynq25_retry_20261214'
while (p/'status.txt').read_text().strip()=='running':
 if not Path('/proc/401560').exists():raise SystemExit('launcher missing before completion')
 time.sleep(15)
status=(p/'status.txt').read_text().strip()
if status!='tool_completed_needs_score_check':raise SystemExit('tool state: '+status)
got=[float(x) for x in (p/'tb_data/csim_results.log').read_text().split()];ref=[float(x) for x in (p/'tb_data/tb_output_predictions.dat').read_text().split()]
assert len(got)==len(ref)==4096 and all(math.isfinite(x) for x in got)
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
a={str(f.relative_to(p/'firmware')):sha(f) for f in (p/'firmware').rglob('*') if f.is_file() and f.suffix not in ('.so','.o')}
b={str(f.relative_to(origin/'firmware')):sha(f) for f in (origin/'firmware').rglob('*') if f.is_file() and f.suffix not in ('.so','.o')}
d=[abs(a-b) for a,b in zip(got,ref)]
r={'scope':'one exploratory image HLS C simulation; not RTL, board or accuracy evaluation','samples':1,'scores':4096,'max_abs_error_to_prior_host':max(d),'scores_within_1e-5':sum(x<=1e-5 for x in d),'firmware_identical_to_queued':a==b,'firmware_files':len(a),'unsupported_option_error_in_log':'Unknown option' in (p/'csim.log').read_text(),'tcl_sha256':sha(p/'build_prj.tcl')}
r['passed']=r['scores_within_1e-5']==4096 and r['firmware_identical_to_queued'] and not r['unsupported_option_error_in_log']
(p/'checked.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(0 if r['passed'] else 1)
