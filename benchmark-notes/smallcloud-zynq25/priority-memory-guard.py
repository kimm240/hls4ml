#!/usr/bin/env python3
"""Pause only the SmallCloudNet process tree early under memory pressure, including detached groups."""
import argparse
import json
import os
from pathlib import Path
import signal
import time

p=argparse.ArgumentParser()
p.add_argument('root_pid',type=int)
p.add_argument('record',type=Path)
a=p.parse_args()
if a.record.exists(): raise SystemExit('refusing to overwrite monitor record')
def procs():
    result={}
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit(): continue
        try:
            text=(entry/'stat').read_text(); fields=text[text.rfind(')')+2:].split()
            result[int(entry.name)]={'state':fields[0],'ppid':int(fields[1]),'start':int(fields[19])}
        except (FileNotFoundError,ProcessLookupError,PermissionError,IndexError,ValueError): pass
    return result
def memory(): return int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
initial=procs()
if a.root_pid not in initial: raise SystemExit('root process missing')
identity=initial[a.root_pid]['start']; held={}; events=[]
def save(state):
    data={'state':state,'root_pid':a.root_pid,'root_start_ticks':identity,'events':events,'available_kib':memory(),
          'pause_below_kib':30*1024*1024,'resume_above_kib':34*1024*1024,'updated_unix':time.time()}
    tmp=a.record.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2)+'\n');os.replace(tmp,a.record)
save('watching')
while True:
    ps=procs(); root=ps.get(a.root_pid)
    if root is None or root['start']!=identity or root['state']=='Z': break
    m=memory()
    if not held and m<30*1024*1024:
        tree={a.root_pid}; old=0
        while old!=len(tree):
            old=len(tree);tree.update(pid for pid,x in ps.items() if x['ppid'] in tree)
        for pid in sorted(tree,reverse=True):
            if pid==os.getpid() or ps[pid]['state'] in ('T','t','Z'): continue
            try: os.kill(pid,signal.SIGSTOP);held[pid]=ps[pid]['start']
            except (ProcessLookupError,PermissionError): pass
        events.append({'event':'paused','unix':time.time(),'available_kib':m,'pids':sorted(held)})
    elif held and m>34*1024*1024:
        for pid,start in list(held.items()):
            if pid in ps and ps[pid]['start']==start:
                try: os.kill(pid,signal.SIGCONT)
                except (ProcessLookupError,PermissionError): pass
        events.append({'event':'resumed','unix':time.time(),'available_kib':m,'pids':sorted(held)});held={}
    save('paused_memory' if held else 'watching');time.sleep(1)
ps=procs()
for pid,start in held.items():
    if pid in ps and ps[pid]['start']==start:
        try: os.kill(pid,signal.SIGCONT)
        except (ProcessLookupError,PermissionError): pass
save('finished')
