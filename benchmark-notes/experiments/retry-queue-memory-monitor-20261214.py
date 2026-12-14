#!/usr/bin/env python3
"""Sample named job process trees; summed RSS can double-count shared pages."""
import csv,datetime,os,time
from pathlib import Path
roots={"relu1024_retry":395390,"rf_integer":384381,"smallcloud":384389,"rf_serial_relu":384397,"rf_integer_cosim3":387012,"yolo_zcu104":396786}
out=Path(__file__).resolve().parent
hz=os.sysconf("SC_CLK_TCK")
pages=os.sysconf("SC_PAGE_SIZE")
def processes():
 ps={}
 for p in Path("/proc").iterdir():
  if not p.name.isdigit():continue
  try:
   s=(p/"stat").read_text(); f=s[s.rfind(")")+2:].split()
   ps[int(p.name)]={"state":f[0],"ppid":int(f[1]),"utime":int(f[11]),"stime":int(f[12]),"start":int(f[19]),"vsize":int(f[20]),"rss_pages":int(f[21])}
  except (OSError,IndexError,ValueError):pass
 return ps
ps=processes()
if not all(pid in ps for pid in roots.values()):raise SystemExit("job root missing")
starts={k:ps[v]["start"] for k,v in roots.items()}
with (out/"samples.csv").open("x",newline="",buffering=1) as f:
 w=csv.writer(f);w.writerow(["utc","job","root_pid","root_start_ticks","processes","sum_rss_bytes","sum_vsize_bytes","sum_cpu_seconds","mem_available_kib"])
 while roots:
  ps=processes()
  avail=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
  for name,pid in list(roots.items()):
   if pid not in ps or ps[pid]["start"]!=starts[name] or ps[pid]["state"]=="Z":
    del roots[name];continue
   tree={pid};last=0
   while len(tree)!=last:
    last=len(tree);tree.update(k for k,v in ps.items() if v["ppid"] in tree)
   w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(),name,pid,starts[name],len(tree),
               sum(max(ps[k]["rss_pages"],0)*pages for k in tree),sum(ps[k]["vsize"] for k in tree),
               sum((ps[k]["utime"]+ps[k]["stime"])/hz for k in tree),avail])
  time.sleep(30)
(out/"monitor_complete.txt").write_text("All monitored launcher roots exited. Inspect each job status and logs.\n")
