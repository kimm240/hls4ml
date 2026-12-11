#include <cmath>
#include <iostream>
void test_perfection(float alpha,float beta,float a[32][32],float b[32][32],float c[32][32]);
int main() {
 float a[32][32], b[32][32], c[32][32], ref[32][32];
 for(int i=0;i<32;i++) for(int j=0;j<32;j++){a[i][j]=1+(i+j)%3;ref[i][j]=a[i][j];b[i][j]=0.25f;c[i][j]=0.125f;}
 const float alpha=0.5f;
 for(int i=0;i<32;i++) for(int j=0;j<32;j++){
  float saved=ref[i][j]*alpha;
  for(int k=0;k<32;k++) ref[i][j]=(ref[i][j]+(saved*b[i][k])*c[k][j])+0.0f;
  ref[i][j]+=saved;
 }
 test_perfection(alpha,0.0f,a,b,c);
 int wrong=0;float maxerr=0;
 for(int i=0;i<32;i++) for(int j=0;j<32;j++){
  float err=std::fabs(a[i][j]-ref[i][j]);if(err>maxerr)maxerr=err;
  if(err>0.0001f){if(wrong<4)std::cout<<i<<","<<j<<" expected="<<ref[i][j]<<" got="<<a[i][j]<<"\n";wrong++;}
 }
 std::cout<<"mismatches="<<wrong<<"/1024 maxerr="<<maxerr<<"\n";return wrong!=0;
}
