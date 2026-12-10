#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> out[8][128]);
int main() {
  ap_int<32> out[8][128];
  for(int c=0;c<8;c++) for(int p=0;p<128;p++) out[c][p]=-1;
  prefix(out);
  int mismatches=0;
  for(int c=0;c<8;c++) for(int p=0;p<128;p++) {
    int expected=(c>=2 && c<6 && p>=4 && p<124)?c*255:-1;
    if(out[c][p].to_int()!=expected) ++mismatches;
  }
  std::cout<<"mismatches="<<mismatches<<"/1024\n";
  return mismatches!=0;
}
