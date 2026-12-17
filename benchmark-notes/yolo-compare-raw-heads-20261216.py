#!/usr/bin/env python3
"""Compare a completed one-image YOLO raw-head RTL dump with its host reference."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
SIZES=(255*80*80,255*40*40,255*20*20)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
 return h.hexdigest()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--rtl',type=Path,required=True); ap.add_argument('--reference',type=Path,required=True); ap.add_argument('--fixture-identity',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); args=ap.parse_args()
 if args.output.exists(): raise ValueError('output already exists')
 identity=json.loads(args.fixture_identity.read_text()); expected_hash=identity['expected_text_sha256']; actual_hash=sha(args.reference)
 if actual_hash!=expected_hash: raise ValueError('host-reference hash mismatch')
 ref=np.fromfile(args.reference,dtype=np.float64,sep=' '); got=np.fromfile(args.rtl,dtype=np.float64,sep=' ')
 if ref.size!=sum(SIZES) or got.size!=sum(SIZES): raise ValueError(f'expected {sum(SIZES)} values; reference={ref.size} rtl={got.size}')
 if not np.isfinite(ref).all() or not np.isfinite(got).all(): raise ValueError('nonfinite value')
 heads=[]; start=0
 for i,n in enumerate(SIZES):
  x=ref[start:start+n]; y=got[start:start+n]; err=np.abs(x-y); heads.append({'head':i,'values':n,'max_abs_error':float(err.max()),'mean_abs_error':float(err.mean()),'rmse':float(np.sqrt(np.mean((x-y)**2))),'exact_decimal_equal':int(np.count_nonzero(x==y))}); start+=n
 result={'scope':'one real image, all three raw heads; candidate co-simulation dump compared against scalar hls4ml host reference, text output precision applies; decode/NMS and held-out accuracy excluded','dump_provenance':'unverified; inspect generated co-simulation execution and output paths','reference_sha256':actual_hash,'rtl_sha256':sha(args.rtl),'fixture_identity_sha256':sha(args.fixture_identity),'values':sum(SIZES),'heads':heads,'tolerance_pass':None,'note':'No numerical tolerance is predeclared; inspect error and output text precision before drawing an equivalence conclusion.'}; args.output.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result))
if __name__=='__main__':
 try: main()
 except (OSError,ValueError,KeyError) as e: print(f'comparison failed: {e}',file=sys.stderr); sys.exit(1)
