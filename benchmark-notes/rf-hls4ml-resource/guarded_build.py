#!/usr/bin/env python3
"""Run FINN build with memory reserve; preserve command timing and status."""
import datetime
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import time
root=Path(__file__).resolve().parent
os.chdir(root)
status=root/'guarded_build_status.json'
if status.exists() or (root/'build.log').exists(): raise SystemExit('run already exists')
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def mem(): return int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
data={'state':'waiting_memory','enqueued_utc':utc(),'start_threshold_kib':24*1024*1024,
      'pause_below_kib':16*1024*1024,'resume_above_kib':20*1024*1024,
      'events':[],'scope':'hls4ml Resource RF full-model HLS synthesis; excludes generation and simulation'}
def save():
    data['updated_utc']=utc();tmp=status.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2)+'\n');os.replace(tmp,status)
save()
while mem()<data['start_threshold_kib']:
    data['available_kib']=mem();save();time.sleep(10)
start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
data.update(state='running',started_utc=utc(),start_available_kib=mem());save()
with (root/'build.log').open('xb') as log:
    proc=subprocess.Popen(['bash','run_resource_synth.sh'],stdout=log,stderr=subprocess.STDOUT,
                          stdin=subprocess.DEVNULL,start_new_session=True)
    data['pid']=proc.pid;save();paused=False;pause_start=0;pause_seconds=0
    while proc.poll() is None:
        available=mem();data['available_kib']=available
        if not paused and available<data['pause_below_kib']:
            try: os.killpg(proc.pid,signal.SIGSTOP)
            except ProcessLookupError: break
            paused=True;pause_start=time.monotonic();data['events'].append({'state':'paused','utc':utc(),'available_kib':available})
        elif paused and available>data['resume_above_kib']:
            try: os.killpg(proc.pid,signal.SIGCONT)
            except ProcessLookupError: break
            pause_seconds+=time.monotonic()-pause_start;paused=False;data['events'].append({'state':'resumed','utc':utc(),'available_kib':available})
        data['state']='paused_memory' if paused else 'running';save();time.sleep(2)
    if paused:
        try: os.killpg(proc.pid,signal.SIGCONT)
        except ProcessLookupError: pass
        pause_seconds+=time.monotonic()-pause_start
    rc=proc.wait()
after=resource.getrusage(resource.RUSAGE_CHILDREN)
text=(root/'build.log').read_text(errors='replace')
ok=rc==0 and 'RESOURCE_SYNTH_REPORT_PASS' in text
data.update(state='completed' if ok else 'failed',exit_code=rc,ended_utc=utc(),
            wall_seconds=time.monotonic()-start,memory_paused_seconds=pause_seconds,
            child_user_cpu_seconds=after.ru_utime-before.ru_utime,
            child_system_cpu_seconds=after.ru_stime-before.ru_stime)
save()
raise SystemExit(0 if ok else 1)
