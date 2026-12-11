#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> out[8][128]);
int main(){
 int wrong=0;
 for(int t=0;t<3;t++){
  ap_int<32> out[8][128];
  for(int c=0;c<8;c++) for(int j=0;j<128;j++) out[c][j]=(t-1)*300+100*c+j;
  prefix(out);
  for(int c=0;c<8;c++) for(int j=0;j<128;j++){
   int want=2*((t-1)*300+100*c)+j,got=out[c][j].to_int();
   if(got!=want){if(wrong<4)std::cout<<t<<","<<c<<","<<j<<" expected="<<want<<" got="<<got<<"\n";wrong++;}
  }
 }
 std::cout<<"mismatches="<<wrong<<"/3072\n";return wrong!=0;
}
