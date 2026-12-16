#!/usr/bin/env python3
"""Summarize sampled FIFO ready/valid bits; this does not prove deadlock."""
import argparse, json, re
from collections import Counter
from pathlib import Path

def summarize(index_path, log_path):
    index=json.loads(index_path.read_text()); ids=index['fifo_ids']
    if len(set(ids)) != len(ids): raise ValueError('duplicate FIFO identifiers')
    snapshots=[]
    text=log_path.read_text()
    # Ignore a final line that the running simulator has not finished writing.
    lines=text.splitlines() if text.endswith('\n') else text.splitlines()[:-1]
    for line in lines:
        if not line.startswith('fifo_snapshot '): continue
        m=re.fullmatch(r'fifo_snapshot cycle=(\d+) ready_valid=([01]+)', line)
        if not m: raise ValueError('malformed snapshot line')
        cycle=int(m.group(1)); bits=m.group(2)
        if len(bits)!=2*len(ids): raise ValueError('snapshot length mismatch')
        if snapshots and cycle <= snapshots[-1]['cycle']: raise ValueError('cycles not strictly increasing')
        states={str(n):bits[2*i:2*i+2] for i,n in enumerate(ids)}
        previous=snapshots[-1]['states'] if snapshots else None
        snapshots.append({'cycle':cycle,'counts':dict(sorted(Counter(states.values()).items())),
                          'changed_fifo_ids':None if previous is None else [int(n) for n in states if states[n]!=previous[n]],'states':states})
    return {'snapshot_count':len(snapshots),'fifo_count':len(ids),'snapshots':snapshots,
            'encoding':'ready then valid: 00, 01, 10, 11',
            'limits':['Instantaneous samples only; equal snapshots do not rule out intervening transitions',
                      'ready/valid alone do not establish occupancy or deadlock',
                      'surrogate IP simulation; not FPGA latency or correctness']}

def main():
    p=argparse.ArgumentParser();p.add_argument('--index',type=Path,default=Path(__file__).with_name('fifo_index.json'));p.add_argument('--log',type=Path,default=Path(__file__).with_name('infer.log'));p.add_argument('--output',type=Path);a=p.parse_args()
    r=summarize(a.index,a.log); text=json.dumps(r,indent=2)+'\n'
    if a.output: a.output.write_text(text)
    else: print(text,end='')
if __name__=='__main__':main()
