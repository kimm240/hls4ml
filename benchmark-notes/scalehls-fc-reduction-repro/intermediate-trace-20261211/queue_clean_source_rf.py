from pathlib import Path
import json,os,subprocess,time,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208')
timing=root/'timing'; result=timing/'scalehls_clean_source_rf_queue_20261211.json'
build=timing/'scalehls_provenance_clean_build_20261211.json'
source=root/'rf/run_stable_read_fc_freshcompile_20261211.py'
dest=root/'rf/run_scalehls_clean_source_rf_20261211.py'
d={'state':'waiting_for_clean_build','scope':'Run full RF compiler and native 220 real + 32 synthetic only if isolated source build succeeds'}
def save():
 q=result.with_suffix('.tmp');q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,result)
save()
try:
 while True:
  b=json.loads(build.read_text())
  if b['state']=='completed':break
  if b['state']=='failed':d.update(state='not_started',reason='clean build failed',build_result=b);save();raise SystemExit(0)
  try:cmd=Path('/proc/868380/cmdline').read_bytes()
  except FileNotFoundError:cmd=b''
  if b'scalehls_clean_provenance.py' not in cmd:
   d.update(state='not_started',reason='build process is absent without terminal result',build_result=b);save();raise SystemExit(0)
  time.sleep(10)
 s=source.read_text()
 replacements=[('scalehls_stable_read_fc_freshcompile_20261211','scalehls_clean_source_rf_20261211'),('scalehls-reduction-private/build-private/bin','scalehls-provenance-clean-20261211/build/bin'),('scalehls-private-opt','scalehls-prov-opt'),('scalehls-private-translate','scalehls-prov-translate')]
 for before,after in replacements:
  assert before in s,before
  s=s.replace(before,after)
 dest.write_text(s);d.update(state='running',build_result=b);save()
 cmd=['python3',str(timing/'timed_stage.py'),'--run-id','scalehls-clean-source-rf','--stage','compiler-and-native','--record',str(timing/'scalehls_clean_source_rf_20261211.json'),'--log',str(timing/'scalehls_clean_source_rf_20261211.log'),'--cwd',str(root),'--','bash','-c','ulimit -v 8388608; exec nice -n 15 python3 "$1"','bounded',str(dest)]
 r=subprocess.run(cmd,cwd=root)
 p=root/'rf/scalehls_clean_source_rf_20261211/result.json'
 result_data=json.loads(p.read_text()) if p.exists() else None
 d.update(state='finished' if r.returncode==0 else 'failed',exit_code=r.returncode,rf_result=result_data)
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
