#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> out[8][128]);
int main() {
  ap_int<32> out[8][128];
  prefix(out);
  int mismatches=0;
  for (int c=0;c<8;++c) for(int p=0;p<128;++p) {
    int got=out[c][p].to_int(), expected=c*255;
    if (got!=expected) {
      if (mismatches<8) std::cout<<c<<","<<p<<": expected="<<expected<<" actual="<<got<<"\n";
      ++mismatches;
    }
  }
  std::cout<<"mismatches="<<mismatches<<"/1024\n";
  return mismatches != 0;
}
