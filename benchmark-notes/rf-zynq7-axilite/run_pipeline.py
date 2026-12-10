#!/usr/bin/env python3
"""Timed sequential C sim, HLS synth, cosim, and FPGA IP implementation."""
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
status=root/'pipeline_status.json'
if status.exists(): raise SystemExit('refusing to overwrite pipeline status')
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
data={'state':'running','started_utc':utc(),'part':'xc7z020clg400-1',
      'target_clock_ns':40,'scope':'full integer RF model, 5 test vectors, AXI-Lite IP',
      'stages':[],'memory_events':[]}
def save():
    data['updated_utc']=utc(); tmp=status.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2)+'\n');os.replace(tmp,status)
def mem(): return int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
commands=[('csim',['vitis-run','--mode','hls','--config','rf_integer8.cfg','--work_dir','rf_integer8','--csim']),
          ('csynth',['v++','--compile','--mode','hls','--config','rf_integer8.cfg','--work_dir','rf_integer8']),
          ('cosim',['vitis-run','--mode','hls','--config','rf_integer8.cfg','--work_dir','rf_integer8','--cosim']),
          ('impl',['vitis-run','--mode','hls','--config','rf_integer8.cfg','--work_dir','rf_integer8','--impl'])]
save()
for name,command in commands:
    stage={'name':name,'state':'waiting_memory','enqueued_utc':utc(),'argv':command};data['stages'].append(stage);save()
    while mem()<24*1024*1024: time.sleep(10)
    if name=='cosim' and not (root/'rf_integer8/hls/syn').is_dir():
        stage.update(state='failed',error='HLS synthesis directory missing');data['state']='failed';save();raise SystemExit(1)
    if name=='impl' and not (root/'rf_integer8/hls/sim').is_dir():
        stage.update(state='failed',error='HLS cosimulation directory missing');data['state']='failed';save();raise SystemExit(1)
    start=time.monotonic();usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    stage.update(state='running',started_utc=utc(),available_kib=mem());save()
    args=['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && ulimit -s unlimited && exec "$@"','hls-stage',*command]
    with (root/(name+'.log')).open('xb') as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
        stage['pid']=proc.pid;save();paused=False;paused_start=0;paused_total=0
        while proc.poll() is None:
            available=mem()
            if not paused and available<16*1024*1024:
                try: os.killpg(proc.pid,signal.SIGSTOP)
                except ProcessLookupError: break
                paused=True;paused_start=time.monotonic();data['memory_events'].append({'stage':name,'event':'paused','utc':utc(),'available_kib':available});save()
            elif paused and available>20*1024*1024:
                try: os.killpg(proc.pid,signal.SIGCONT)
                except ProcessLookupError: break
                paused_total+=time.monotonic()-paused_start;paused=False;data['memory_events'].append({'stage':name,'event':'resumed','utc':utc(),'available_kib':available});save()
            time.sleep(3)
        if paused:
            try: os.killpg(proc.pid,signal.SIGCONT)
            except ProcessLookupError: pass
            paused_total+=time.monotonic()-paused_start
        rc=proc.wait()
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    text=(root/(name+'.log')).read_text(errors='replace')
    gate={'csim':'PASS: 5 samples, all 55 integer outputs matched QONNX' in text,
          'csynth':(root/'rf_integer8/hls/syn').is_dir(),
          'cosim':'C/RTL co-simulation finished: PASS' in text,
          'impl':rc==0}[name]
    stage.update(state='complete' if rc==0 and gate else 'failed',exit_code=rc,
                 ended_utc=utc(),wall_seconds=time.monotonic()-start,memory_paused_seconds=paused_total,
                 child_user_cpu_seconds=after.ru_utime-usage.ru_utime,
                 child_system_cpu_seconds=after.ru_stime-usage.ru_stime,gate_pass=gate)
    save()
    if stage['state']=='failed':data['state']='failed';save();raise SystemExit(1)
data.update(state='complete',ended_utc=utc());save()
