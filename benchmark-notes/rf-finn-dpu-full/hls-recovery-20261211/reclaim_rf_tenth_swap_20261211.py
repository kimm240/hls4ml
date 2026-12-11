from pathlib import Path
import os,json,time,datetime,subprocess
root=Path("/home/user/ai-toolchain-benchmark-20261208/timing");cg=Path("/sys/fs/cgroup/user.slice/user-1000.slice/session-29.scope");out=root/"reclaim_rf_tenth_swap_20261211.json";swap=root/"recovery-swap-tenth-20261211.swap"
r={"scope":"one 8GiB temporary swap and bounded reclaim of stopped original RF HLS session, reserve at least 12GiB swap; stop on resume", "events":[],"started_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
def mem():
 d={}
 for line in Path("/proc/meminfo").read_text().splitlines():
  k,*v=line.split()
  if k[:-1] in ("MemAvailable","SwapFree","SwapCached"):d[k[:-1]]=int(v[0])
 return d
def save():out.write_text(json.dumps(r,indent=2)+"\n")
try:
 assert os.geteuid()==0 and not swap.exists() and b"vitis_hls" in Path("/proc/4530/cmdline").read_bytes()
 assert Path("/proc/4530/stat").read_text().split()[2] in ("T","t")
 assert "session-29.scope" in Path("/proc/4530/cgroup").read_text()
 controller=json.loads((root/"prioritize_rf_after_smallcloud_cache_20261211.json").read_text())
 assert controller["state"]=="paused_memory" and controller["root_start_ticks"]==550858
 assert os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>100*1024**3
 assert os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>64*1024**3
 subprocess.run(["fallocate","-l","8G",str(swap)],check=True);os.chmod(swap,0o600)
 subprocess.run(["mkswap",str(swap)],check=True,stdout=subprocess.DEVNULL);subprocess.run(["swapon",str(swap)],check=True)
 r["swap_added_bytes"]=8*1024**3;save()
 for i in range(7):
  before=mem();state=Path("/proc/4530/stat").read_text().split()[2]
  if state not in ("T","t") or before["SwapFree"]<13*1024**2 or before["MemAvailable"]>19*1024**2:break
  try:
   with (cg/"memory.reclaim").open("w") as f:f.write(str(1024**3))
   result="ok"
  except BlockingIOError:result="EAGAIN"
  r["events"].append({"requested_bytes":1024**3,"result":result,"before_kib":before,"after_kib":mem()});save()
  if result!="ok":break
  time.sleep(1)
 r.update(state="completed",final_kib=mem(),hls_state=Path("/proc/4530/stat").read_text().split()[2])
except Exception as e:r.update(state="failed",error=repr(e))
r["ended_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
