from pathlib import Path
import json,os,time,datetime
p=Path(__file__).resolve().parent;status=p/'synth_queue.json'
def save(state,**kw):
 d={'state':state,'updated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'full RF compiler static-transpose INT8 input; xc7z020 40ns HLS synthesis only',**kw}
 tmp=status.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2)+'\n');os.replace(tmp,status)
def alive(pid,fragment):
 try:
  a=Path('/proc/'+str(pid));return a.joinpath('stat').read_text().split()[2]!='Z' and fragment in a.joinpath('cmdline').read_bytes().decode(errors='replace')
 except FileNotFoundError:return False
d=json.loads((p/'csim_result.json').read_text())
if d.get('matched')!=2420 or d.get('total')!=2420:save('gated_csim220_failed');raise SystemExit(1)
save('waiting_extreme32_csim')
edge=p/'extreme32/result.json'
while not edge.exists():
 # Timed-stage process must still exist; absence means no reliable pending work.
 record=Path('/home/user/ai-toolchain-benchmark-20261208/timing/hls4ml_rf_static_int8_synthetic32.json')
 data=json.loads(record.read_text())
 if not alive(data['wrapper_pid'],'timed_stage.py'):
  save('not_started',reason='extreme32 result missing and test process exited');raise SystemExit(1)
 time.sleep(10)
e=json.loads(edge.read_text())
if e.get('state')!='completed' or e.get('matched')!=352:save('gated_extreme32_failed',result=e);raise SystemExit(1)
if (p/'guarded_build_status.json').exists() or (p/'build.log').exists():save('not_started',reason='build already exists');raise SystemExit(1)
save('waiting_prior_compiler_synth_and_cosim',prior_pids=[23797,21407])
while alive(23797,'python3') or alive(21407,'queue_static_cosim.py'):time.sleep(20)
save('starting_guarded_synthesis')
os.execvp('python3',['python3',str(p/'guarded_build.py')])
