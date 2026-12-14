from pathlib import Path
import hashlib,json,numpy as np
base=Path('/home/user/ai-toolchain-benchmark-20261208');p=Path(__file__).resolve().parent
x=np.load(base/'rf/heldout220.npz')['x'].astype(np.float32).copy()
ref=np.load(base/'engines/allo-rf-squarepool-20261212/outputs.npz')['fp32'].astype(np.float32).copy()
assert x.shape==(220,2,128) and ref.shape==(220,11) and np.isfinite(x).all() and np.isfinite(ref).all()
nhwc=x[:,:,None,:].transpose(0,2,3,1).copy().reshape(220,256)
def rows(a):return (','+chr(10)).join('{'+', '.join(f'{float(v):.9e}f' for v in row)+'}' for row in a)
tb=r'''#include <cmath>
#include <cstdio>
#include "firmware/rf_square.h"
int main() {
 const float inputs[220][256] = {INPUTS};
 const float expected[220][11] = {OUTPUTS};
 int errors=0, top1=0, exact=0; double sum=0; float maxerr=0;
 for(int t=0;t<220;t++) {
  static_assert(input_t::size == 2, "unexpected input stream packing");
  static_assert(result_t::size == 11, "unexpected output stream packing");
  hls::stream<input_t> x("x"); hls::stream<result_t> y("y");
  for(int i=0;i<128;i++) { input_t packet; for(int j=0;j<2;j++) packet[j]=inputs[t][i*2+j]; x.write(packet); }
  rf_square(x,y); result_t out=y.read(); int a=0,b=0;
  for(int j=0;j<11;j++) {
   float got=out[j], delta=std::fabs(got-expected[t][j]);
   if(!std::isfinite(got) || delta>1e-4f) errors++;
   if(got==expected[t][j])exact++; if(got>out[a])a=j; if(expected[t][j]>expected[t][b])b=j;
   if(delta>maxerr)maxerr=delta; sum+=delta;
  }
  if(a==b)top1++;
 }
 std::printf("RESULT samples=220 scores=2420 exact=%d top1=%d max_abs=%.9g mean_abs=%.9g errors=%d\n",exact,top1,maxerr,sum/2420,errors);
 if(errors || top1!=220)return 1;
 std::printf("TEST_PASS samples=220 scores=2420 tolerance=1e-4\n");return 0;
}
'''.replace('INPUTS',rows(nhwc)).replace('OUTPUTS',rows(ref))
(p/'rf_square_test.cpp').write_text(tb)
sha=lambda a:hashlib.sha256(a).hexdigest()
r={'scope':'same 220 FP32 RF inputs and reference as Allo RTL, hls4ml input transposed NHWC; testbench preparation only','nchw_input_sha256':sha(x.tobytes()),'nhwc_input_sha256':sha(nhwc.tobytes()),'reference_sha256':sha(ref.tobytes()),'testbench_sha256':sha((p/'rf_square_test.cpp').read_bytes())}
(p/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
