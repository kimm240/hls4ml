#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> a[8][8], ap_int<32> b[8][8], ap_int<32> c[8][8]);
int main() {
  ap_int<32> a[8][8], b[8][8], c[8][8];
  for(int i=0;i<8;i++) for(int j=0;j<8;j++) { a[i][j]=1+2*i+j; b[i][j]=1+(i+j)%3; c[i][j]=1+(i+j)%2; }
  prefix(a,b,c);
  int wrong=0;
  for(int i=0;i<8;i++) for(int j=0;j<8;j++) {
    int saved=1+2*i+j, want=2*saved;
    for(int k=0;k<8;k++) want+=saved*(1+(i+k)%3)*(1+(k+j)%2);
    int got=a[i][j].to_int();
    if(got!=want) { if(wrong<4) std::cout<<i<<","<<j<<" expected="<<want<<" got="<<got<<"\n"; ++wrong; }
  }
  std::cout<<"mismatches="<<wrong<<"/64\n"; return wrong!=0;
}
