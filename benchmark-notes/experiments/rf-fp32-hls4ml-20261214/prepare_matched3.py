from pathlib import Path
import numpy as np,hashlib,json
b=Path("/home/user/ai-toolchain-benchmark-20261208");p=Path(__file__).parent
x=np.load(b/"rf/heldout220.npz")["x"].astype(np.float32)[:3].copy()
ref=np.load(b/"engines/allo-rf-squarepool-20261212/outputs.npz")["fp32"][:3].copy()
assert x.shape==(3,2,128) and ref.shape==(3,11)
nhwc=x[:,:,None,:].transpose(0,2,3,1).copy().reshape(3,256)
def rows(a):return (","+chr(10)).join("{"+", ".join(f"{float(v):.9e}f" for v in row)+"}" for row in a)
tb="""#include <cmath>
#include <cstdio>
#include "firmware/rf_square.h"
int main() {
 const float inputs[3][256] = {INPUTS};
 const float expected[3][11] = {OUTPUTS};
 int errors=0;
 for(int t=0;t<3;t++) {
  input_t x[256]; result_t y[11];
  for(int i=0;i<256;i++)x[i]=inputs[t][i];
  rf_square(x,y);
  for(int j=0;j<11;j++) {
   float got=y[j],delta=std::fabs(got-expected[t][j]);
   if(!std::isfinite(got) || delta>1e-4f) {
    std::printf("FAIL frame=%d score=%d actual=%.9g expected=%.9g delta=%.9g\\n",t,j,got,expected[t][j],delta);errors++;
   }
  }
 }
 if(errors)return 1;
 std::printf("TEST_PASS samples=3 scores=33 tolerance=1e-4\\n");return 0;
}
""".replace("INPUTS",rows(nhwc)).replace("OUTPUTS",rows(ref)).replace("\\\\n","\\n")
(p/"rf_square_test.cpp").write_text(tb)
d={"scope":"same first 3 RF frames and PyTorch reference as Allo RTL test; input transposed to NHWC for hls4ml",
"nchw_input_sha256":hashlib.sha256(x.tobytes()).hexdigest(),"nhwc_input_sha256":hashlib.sha256(nhwc.tobytes()).hexdigest(),
"reference_sha256":hashlib.sha256(ref.tobytes()).hexdigest(),"testbench_sha256":hashlib.sha256((p/"rf_square_test.cpp").read_bytes()).hexdigest()}
(p/"manifest.json").write_text(json.dumps(d,indent=2)+chr(10));print(json.dumps(d,indent=2))
