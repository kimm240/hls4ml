from pathlib import Path
import json,time,subprocess
root=Path('/home/user/ai-toolchain-benchmark-20261208')
out=root/'rf/dpu_synthesis/b512_xc7z020_candidate_20261210';out.mkdir(exist_ok=False)
r={'status':'waiting_for_prior_hls','scope':'exploratory shared DPU B512 RTL synthesis on xc7z020clg400-1; inferred package candidate, no board model or runtime established; not per-model resources'}
def save():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
def alive(pid):
 try:return Path(f'/proc/{pid}/stat').read_text().split(') ',1)[1][0]!='Z'
 except FileNotFoundError:return False
save()
try:
 while alive(298608):time.sleep(30)
 r['status']='waiting_for_memory';save()
 while True:
  mem=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
  if mem>=38*1024*1024:break
  time.sleep(30)
 script=(root/'rf/dpu_synthesis/dpu_ooc.tcl').read_text()
 script=script.replace('DPUCZDX8G_ISA1_B4096.vh','DPUCZDX8G_ISA1_B512.vh').replace('b4096_ooc','b512_xc7z020_candidate_20261210').replace('xczu7ev-ffvc1156-2-e','xc7z020clg400-1')
 (out/'synth.tcl').write_text(script);r['status']='synthesizing';save();t=time.monotonic()
 with (out/'vivado.log').open('w') as log:p=subprocess.run(['/tools/Xilinx/Vivado/2024.2/bin/vivado','-mode','batch','-source',str(out/'synth.tcl'),'-nolog','-nojournal'],cwd=out,stdout=log,stderr=subprocess.STDOUT)
 report=out/'utilization.rpt';r.update(status='finished_needs_report_review' if p.returncode==0 and report.exists() else 'failed_or_incomplete',exit_code=p.returncode,wall_seconds=time.monotonic()-t,report_present=report.exists())
except Exception as e:r.update(status='failed',error=repr(e))
save()
