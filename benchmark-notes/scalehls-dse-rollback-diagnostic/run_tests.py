from pathlib import Path
import json,os,time,subprocess,re,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208');rf=root/'rf'
engine=root/'engines/scalehls-dse-diagnostic-20261211';out=rf/'scalehls_dse_diagnostic_validation_20261211';out.mkdir(exist_ok=True)
dest=out/'result.json';d={'state':'waiting_for_build','scope':'Instrument per-band mutation in DSE before unsafe fallback','limitations':['diagnostic compiler emits extra log output','constructed example only; not RTL or FPGA','pre/post IR comparison excludes hardware metadata']}
def save():
 p=out/'result.tmp';p.write_text(json.dumps(d,indent=2)+'\n');os.replace(p,dest)
def live(pid):
 try:
  a=(Path('/proc')/str(pid)/'stat').read_text().rsplit(') ',1)[1].split()
  return a[0],a[19]
 except (FileNotFoundError,ProcessLookupError):return None
save()
try:
 initial=live(882014)
 if not initial:raise RuntimeError('build process absent')
 while True:
  b=json.loads((engine/'build_result.json').read_text())
  if b['state']=='completed':break
  if b['state']=='failed':d.update(state='build_failed',build=b);save();raise SystemExit(0)
  now=live(882014)
  if not now or now[0]=='Z' or now[1]!=initial[1]:raise RuntimeError('build process disappeared')
  time.sleep(10)
 s=(rf/'scalehls_dse_status_stronger_20261211/run.py').read_text()
 for a,b in [('scalehls_dse_status_stronger_20261211','scalehls_dse_diagnostic_stronger_20261211'),('scalehls-dse-rollback-typed-20261211','scalehls-dse-diagnostic-20261211'),('scalehls-status-opt','scalehls-diag-opt'),('scalehls-status-translate','scalehls-diag-translate')]:
  assert a in s,a;s=s.replace(a,b)
 p=rf/'scalehls_dse_diagnostic_stronger_20261211';p.mkdir(exist_ok=True);(p/'run.py').write_text(s)
 d['state']='running';save();t=time.monotonic()
 with (out/'runner.log').open('w') as f:r=subprocess.run([str(root/'.venv/bin/python'),str(p/'run.py')],stdout=f,stderr=subprocess.STDOUT)
 d.update(runner_exit=r.returncode,wall_seconds=time.monotonic()-t)
 report=json.loads((p/'result.json').read_text());log=(p/'full_dse.log').read_text(errors='replace')
 events=[{'index':int(i),'applied':int(a),'changed':int(c)} for i,a,c in re.findall(r'DSE_DIAG_BAND index=(\d+) applied=(\d+) changed=(\d+)',log)]
 first_rejected=next((i for i,x in enumerate(events) if not x['applied']),len(events))
 d.update(test=report,events=events,changed_before_rejection=any(x['applied'] and x['changed'] for x in events[:first_rejected]))
 d['state']='completed' if r.returncode==0 and report.get('state')=='passed' else 'failed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
