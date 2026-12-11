from pathlib import Path
import json,os,time,subprocess,hashlib,struct,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208')
rf=root/'rf'; board=rf/'zynq7_finn_fresh4400_20261211'
out=rf/'scalehls_clean_source_fresh4400_20261211';out.mkdir(exist_ok=True)
audit=root/'timing/scalehls_clean_source_rf_audit_20261211.json'
d={'state':'waiting_for_audit','scope':'New clean-source ScaleHLS generated native C++ vs physical FINN board output on same 4400 RF inputs','limitations':['ScaleHLS native C++, not ScaleHLS RTL or FPGA','separate executions','native wall time is not FPGA latency','dataset accuracy not generalization']}
def save():
 q=out/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,out/'result.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
save()
try:
 while True:
  a=json.loads(audit.read_text())
  if a.get('state')=='passed':break
  if a.get('state')=='failed':d.update(state='not_started',reason='clean-source audit failed',audit=a);save();raise SystemExit(0)
  try:cmd=Path('/proc/870004/cmdline').read_bytes()
  except FileNotFoundError:cmd=b''
  if b'audit_scalehls_clean_source_rf_20261211.py' not in cmd:raise RuntimeError('audit process missing before terminal state')
  time.sleep(10)
 inp=rf/'fresh4400_finn_integer_inputs.txt'
 fixtures=board/'fixtures.txt'
 boardrun=json.loads((board/'board_run.json').read_text())
 qonnx=json.loads((board/'qonnx_all4400_result.json').read_text())
 assert boardrun.get('state')=='completed' and boardrun.get('matched_outputs')==48400
 assert qonnx.get('state')=='completed' and qonnx.get('matched_outputs')==48400
 rows=[list(map(int,line.split())) for line in inp.read_text().splitlines()]
 expected=[list(map(int,line.split())) for line in fixtures.read_text().splitlines()]
 assert len(rows)==len(expected)==4400
 assert all(len(x)==256 for x in rows) and all(len(x)==267 for x in expected)
 assert all(x==y[:256] for x,y in zip(rows,expected))
 actual_board=[]
 for b in boardrun['batches']:
  name='batch_%04d_%03d.output.bin'%(b['offset'],b['count'])
  raw=(board/name).read_bytes();assert len(raw)==b['count']*60
  actual_board.extend(list(struct.iter_unpack('<15i',raw)))
 assert len(actual_board)==4400
 assert all(list(z[:11])==y[256:] for z,y in zip(actual_board,expected))
 exe=rf/'scalehls_clean_source_rf_20261211/rf_patched_native'
 d.update(state='running',input_sha256=sha(inp),fixture_sha256=sha(fixtures),binary_sha256=sha(exe))
 save();t=time.monotonic()
 with inp.open('rb') as fi,(out/'generated_output.txt').open('wb') as fo,(out/'stderr.log').open('wb') as fe:
  proc=subprocess.run([str(exe)],stdin=fi,stdout=fo,stderr=fe)
 elapsed=time.monotonic()-t
 values=[int(x) for x in (out/'generated_output.txt').read_text().split()]
 assert proc.returncode==0 and len(values)==48400
 scores=[z for row in actual_board for z in row[:11]]
 errors=[abs(x-y) for x,y in zip(values,scores)]
 d.update(state='passed' if not any(errors) else 'mismatch',samples=4400,matched_outputs=sum(x==0 for x in errors),total_outputs=len(errors),max_abs_error=max(errors),native_process_wall_seconds=elapsed,board_qonnx_all4400_checked=True,exit_code=proc.returncode)
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
