#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> out[8][128]);
int main(){
 int wrong=0;
 for(int t=0;t<3;++t){
  ap_int<32> out[8][128];
  for(int c=0;c<8;++c) for(int p=0;p<128;++p) out[c][p]=t*1000+c*128+p;
  prefix(out);
  for(int c=0;c<8;++c) for(int p=0;p<128;++p){
   int got=out[c][p].to_int(),want=200*c+p;
   if(got!=want){if(wrong<4)std::cout<<t<<","<<c<<","<<p<<" expected="<<want<<" got="<<got<<"\n";++wrong;}
  }
 }
 std::cout<<"mismatches="<<wrong<<"/3072\n";return wrong!=0;
}
