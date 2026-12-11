from pathlib import Path
import json,time,os,hashlib,traceback,datetime
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'timing'
out=p/'scalehls_clean_source_rf_audit_20261211.json'
queue=p/'scalehls_clean_source_rf_queue_20261211.json'
build=p/'scalehls_provenance_clean_build_20261211.json'
d={'state':'waiting','scope':'Audit clean-source compiler build and full RF verification independently of wrapper exit status','limitations':['prebuilt LLVM/MLIR dependencies','finite native test only, no RTL or FPGA claim']}
def save():
 d['updated_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 q=out.with_suffix('.tmp');q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,out)
def identity(pid):
 try:
  path=Path('/proc')/str(pid)
  stat=(path/'stat').read_text().rsplit(') ',1)[1].split()
  return stat[0],stat[19],(path/'cmdline').read_bytes()
 except (FileNotFoundError,ProcessLookupError):return None
try:
 start=identity(869458)
 if not start or b'queue_scalehls_clean_source_rf_20261211.py' not in start[2]:raise RuntimeError('queue process missing or wrong identity at audit start')
 d['queue_start_ticks']=start[1];save()
 while True:
  q=json.loads(queue.read_text())
  if q.get('state') in ('finished','failed','not_started'):break
  live=identity(869458)
  if not live or live[0]=='Z' or live[1]!=start[1] or b'queue_scalehls_clean_source_rf_20261211.py' not in live[2]:
   d.update(state='failed',reason='queue process missing before terminal result',queue_result=q);save();raise SystemExit(1)
  time.sleep(10)
 b=json.loads(build.read_text())
 d.update(build_result=b,queue_state=q.get('state'),queue_exit=q.get('exit_code'))
 rf=q.get('rf_result') or {};v=rf.get('verification') or {};real=v.get('real220') or {};synthetic=v.get('synthetic32') or {}
 generated=root/'rf/scalehls_clean_source_rf_20261211/generated.cpp'
 valid=(b.get('state')=='completed' and q.get('state')=='finished' and q.get('exit_code')==0 and rf.get('status')=='finished' and v.get('status')=='completed' and real.get('matched')==real.get('total')==2420 and synthetic.get('matched')==synthetic.get('total')==352 and generated.is_file())
 d.update(state='passed' if valid else 'failed',rf_result=rf)
 if generated.exists():d['generated_cpp_sha256']=hashlib.sha256(generated.read_bytes()).hexdigest()
 t=p/'scalehls_clean_source_rf_20261211.json'
 if t.exists():d['timing']=json.loads(t.read_text())
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()