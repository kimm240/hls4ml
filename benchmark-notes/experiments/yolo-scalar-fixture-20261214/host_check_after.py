from pathlib import Path
import hashlib,json,time,numpy as np
p=Path(__file__).resolve().parent;base=p.parent
while (p/'status.txt').read_text().strip() in ('compiling','running'):
 if not Path('/proc/402609').exists():raise SystemExit('launcher missing before terminal state')
 time.sleep(15)
state=(p/'status.txt').read_text().strip()
if state!='tool_completed_needs_score_check':raise SystemExit('tool state: '+state)
lines=(p/'tb_data/csim_results.log').read_text().splitlines(); assert len(lines)==3
with np.load(base/'live_same_input_scalar_recheck_20261214/scalar_outputs.npz') as z:
 heads=[]
 for i in range(3):
  got=np.fromstring(lines[i],sep=' ',dtype=np.float64); ref=z['head%d'%i].astype(np.float64).ravel(); assert got.shape==ref.shape and np.isfinite(got).all()
  d=np.abs(got-ref); ok=np.isclose(got,ref,rtol=1e-5,atol=1e-5)
  heads.append({'head':i,'values':int(ref.size),'within_tolerance':int(ok.sum()),'max_abs':float(d.max())})
log=(p/'run.log').read_text(); idx=log.index('Predictions\n')+len('Predictions\n');pred=log[idx:].splitlines()[:3]
with np.load(base/'live_same_input_scalar_recheck_20261214/scalar_outputs.npz') as z:
 diagnostics=[]
 for i in range(3):
  got=np.fromstring(pred[i],sep=' ',dtype=np.float64); ref=z['head%d'%i].astype(np.float64).ravel(); assert got.shape==ref.shape
  diagnostics.append({'head':i,'values':int(ref.size),'within_tolerance':int(np.isclose(got,ref,rtol=1e-5,atol=1e-5).sum())})
r={'scope':'one-image corrected testbench linked to prior scalar host library; printed decimal tolerance; not HLS C simulation, RTL or FPGA','rtol':1e-5,'atol':1e-5,'heads':heads,'diagnostic_heads':diagnostics,'passed':all(x['within_tolerance']==x['values'] for x in heads+diagnostics)}
(p/'checked.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(0 if r['passed'] else 1)
