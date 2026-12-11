#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> out[8][128]);
int main() {
  ap_int<32> out[8][128];
  for(int c=0;c<8;c++) for(int p=0;p<128;p++) out[c][p]=100*c+p;
  prefix(out);
  int wrong=0;
  for(int c=0;c<8;c++) for(int p=0;p<128;p++) {
    int want=200*c+p, got=out[c][p].to_int();
    if(got!=want) { if(wrong<4) std::cout<<c<<","<<p<<" expected="<<want<<" got="<<got<<"\n"; ++wrong; }
  }
  std::cout<<"mismatches="<<wrong<<"/1024\n"; return wrong!=0;
}
