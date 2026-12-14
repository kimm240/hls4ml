#include <cmath>
#include <cstdio>
extern "C" void conv_top(float x[6],float w[48],float b[8],float out[8]);
int main(){
 int fail=0;
 for(int t=0;t<3;t++){
  float x[6],w[48],b[8],out[8];
  for(int i=0;i<6;i++)x[i]=float(i-2+t)*0.25f;
  for(int o=0;o<8;o++){b[o]=float(o-t)*0.125f;for(int i=0;i<6;i++)w[o*6+i]=float((o*6+i+t)%13-6)*0.0625f;}
  conv_top(x,w,b,out);
  for(int o=0;o<8;o++){float y=b[o];for(int i=0;i<6;i++)y+=x[i]*w[o*6+i];if(!std::isfinite(out[o])||std::fabs(y-out[o])>1e-5f){std::printf("FAIL case=%d output=%d expected=%g actual=%g\n",t,o,y,out[o]);fail++;}}
 }
 if(!fail)std::puts("TEST_PASS cases=3 scores=24");
 return fail?1:0;
}
