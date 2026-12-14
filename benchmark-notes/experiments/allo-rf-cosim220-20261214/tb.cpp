#include <cmath>
#include <cstdio>
#include <cstdint>
void forward(float x[1][2][1][128],float out[1][11]);
int main(){
 FILE* fi=std::fopen("/home/user/ai-toolchain-benchmark-20261208/engines/allo-rf-squarepool-outerpipeoff-cosim220-20261214/input.bin","rb");
 FILE* fr=std::fopen("/home/user/ai-toolchain-benchmark-20261208/engines/allo-rf-squarepool-outerpipeoff-cosim220-20261214/expected.bin","rb");
 if(!fi||!fr){std::fprintf(stderr,"missing binary inputs\n");return 2;}
 int errors=0,exact=0,agree=0;double maxerr=0,totalerr=0;
 for(int t=0;t<220;t++){
  float input[1][2][1][128],actual[1][11],expected[11];
  if(std::fread(input,sizeof(float),256,fi)!=256 || std::fread(expected,sizeof(float),11,fr)!=11){std::fprintf(stderr,"truncated input\n");return 3;}
  forward(input,actual);int ai=0,ei=0;
  for(int i=0;i<11;i++){
   double d=std::fabs(double(actual[0][i])-double(expected[i]));if(actual[0][i]==expected[i])exact++;
   if(!std::isfinite(actual[0][i])||d>1e-4){if(errors<10)std::printf("FAIL sample=%d score=%d delta=%.9g\n",t,i,d);errors++;}
   if(d>maxerr)maxerr=d;totalerr+=d;
   if(actual[0][i]>actual[0][ai])ai=i;if(expected[i]>expected[ei])ei=i;
  }
  if(ai==ei)agree++;
 }
 std::fclose(fi);std::fclose(fr);
 std::printf("RESULT samples=220 scores=2420 exact=%d top1=%d max_abs=%.9g mean_abs=%.9g errors=%d\n",exact,agree,maxerr,totalerr/2420,errors);
 if(errors||agree!=220)return 1;
 std::printf("TEST_PASS samples=220 scores=2420 tolerance=1e-4\n");return 0;
}
