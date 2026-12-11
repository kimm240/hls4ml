from pathlib import Path
import datetime,json,time,os,hashlib,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'timing';out=p/'rf_hls_observed_state_20261211.json'
pid=4530
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def inspect():
 try:
  q=Path('/proc')/str(pid);a=(q/'stat').read_text().rsplit(') ',1)[1].split()
  return {'state':a[0],'start_ticks':int(a[19]),'cmdline':(q/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')}
 except (FileNotFoundError,ProcessLookupError):return None
def save():
 tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2)+'\n');os.replace(tmp,out)
d={'state':'initializing','scope':'Read-only sampled state accounting for existing RF HLS process from observer start only','sample_seconds':5,'limitations':['unpaused includes sleeping and I/O wait, not CPU time','sampling resolution is 5 seconds','excludes time before observer start','PID exit alone does not prove synthesis success','guard intervention and swapping affect elapsed time'],'pid':pid,'started_utc':now(),'observed_unpaused_seconds':0.0,'observed_stopped_seconds':0.0,'transitions':[]}
try:
 s=inspect()
 if not s or 'vitis_hls' not in s['cmdline'] or s['state']=='Z':raise RuntimeError('expected live HLS process missing')
 ident=s['start_ticks'];d['start_ticks']=ident;prev='stopped' if s['state'] in ('T','t') else 'unpaused'
 d['transitions'].append({'state':prev,'utc':now()});last=time.monotonic();d['state']='observing';save()
 while True:
  time.sleep(5);curtime=time.monotonic();elapsed=curtime-last;last=curtime
  d['observed_'+prev+'_seconds']+=elapsed
  s=inspect()
  if not s or s['start_ticks']!=ident or s['state']=='Z' or 'vitis_hls' not in s['cmdline']:
   d.update(state='process_ended_or_changed',ended_utc=now());break
  curr='stopped' if s['state'] in ('T','t') else 'unpaused'
  if curr!=prev:
   d['transitions'].append({'state':curr,'utc':now(),'linux_state':s['state']});prev=curr
  d['current_state']=curr;d['updated_utc']=now();save()
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
