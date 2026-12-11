
from pathlib import Path
import datetime,hashlib,json,time,traceback
import numpy as np
import torch
from rf_square_pool_model import NetSquare
from rf_rewrite_model import Net2
base=Path('/home/user/ai-toolchain-benchmark-20261208');p=base/'engines/allo-rf-squarepool-20261212'
d={'state':'running','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'same trained RF model with 8x8 square pool and algebraically expanded final FC','limits':['CPU FP32 only, no Allo conversion or hardware','algebraic regrouping can change floating-point rounding','220 same-corpus samples are not a general proof','equivalent real arithmetic but different operation scheduling and parameter representation']}
t=time.monotonic()
try:
 torch.set_num_threads(1)
 state=torch.load(base/'engines/allo-rf-eval-20261211/rf_conv2d_equivalent.pt',map_location='cpu',weights_only=True)
 orig=Net2().eval();orig.load_state_dict(state)
 mod=NetSquare().eval();new={k:v.clone() for k,v in state.items()};new['fc.weight']=state['fc.weight'].repeat_interleave(2,dim=1)*0.5;mod.load_state_dict(new)
 data=np.load(base/'rf/heldout220.npz');x=np.asarray(data['x'],dtype=np.float32)[:,:,None,:];labels=data['y']
 with torch.no_grad():
  a=np.concatenate([orig(torch.from_numpy(x[i:i+1])).numpy() for i in range(len(x))])
  b=np.concatenate([mod(torch.from_numpy(x[i:i+1])).numpy() for i in range(len(x))])
 diff=np.abs(a-b)
 d.update(samples=len(x),outputs=int(a.size),top1_agreement=int(np.sum(a.argmax(1)==b.argmax(1))),exact_scores=int(np.count_nonzero(diff==0)),max_abs_error=float(diff.max()),mean_abs_error=float(diff.mean()),torch_original_correct=int(np.sum(a.argmax(1)==labels)),torch_rewrite_correct=int(np.sum(b.argmax(1)==labels)),input_sha256=hashlib.sha256(x.tobytes()).hexdigest())
 assert np.allclose(a,b,rtol=1e-5,atol=1e-5)
 torch.save(mod.state_dict(),p/'weights.pt')
 np.savez_compressed(p/'outputs.npz',original=a,rewrite=b)
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(p/'cpu_equivalence.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2))
