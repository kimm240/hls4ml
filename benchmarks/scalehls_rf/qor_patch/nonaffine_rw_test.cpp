#include <ap_int.h>
#include <cstdint>
#include <iostream>
void nonaffine_rw(ap_int<32>[16], ap_int<32>[16], ap_int<32>[16]);
int main() {
  ap_int<32> input[16], mem[16], output[16]; int expected[16], finalmem[16];
  uint32_t seed=0x1a2b3cu;
  for(int t=0;t<200;++t){
    for(int i=0;i<16;++i){ mem[i]=i*13-100; finalmem[i]=i*13-100; }
    for(int i=0;i<16;++i){ seed=seed*1664525u+1013904223u; int x=(int(seed%201)-100)*16+(t%2 ? i%2 : 0); input[i]=x; int idx=uint32_t(x)&15u; finalmem[idx]+=x; expected[i]=finalmem[idx]; }
    nonaffine_rw(input,mem,output);
    for(int i=0;i<16;++i) if(output[i].to_int()!=expected[i] || mem[i].to_int()!=finalmem[i]) { std::cerr<<"Mismatch at "<<t<<' '<<i<<'\n'; return 1; }
  }
  std::cout<<"PASS 3200 output and 3200 memory values across 200 transactions\n";
}
