#include <ap_int.h>
#include <cstdint>
#include <iostream>
void nonaffine(ap_int<32>[16], ap_int<32>[256], ap_int<32>[16]);
int main() {
  ap_int<32> input[16], table[256], output[16];
  uint32_t seed = 0x38a719u;
  for (int i=0; i<256; ++i) table[i] = i*7 - 800;
  for (int test=0; test<1000; ++test) {
    for (int i=0; i<16; ++i) { seed=seed*1664525u+1013904223u; input[i]=int(seed%4001)-2000; }
    nonaffine(input,table,output);
    for (int i=0; i<16; ++i) {
      int x=input[i].to_int(); int expected=table[uint32_t(x)&255u].to_int()+x;
      if (output[i].to_int()!=expected) { std::cerr<<"Mismatch at "<<test<<' '<<i<<'\n'; return 1; }
    }
  }
  std::cout<<"PASS 16000 outputs across 1000 test inputs\n";
}
