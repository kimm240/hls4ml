#include <ap_int.h>
#include <iostream>
extern "C" void transpose_top(ap_int<16> a[64],ap_int<16> b[64]);
int main(){for(int t=0;t<5;t++){ap_int<16>a[64],b[64];for(int i=0;i<64;i++)a[i]=(t*17+i*7)%201-100;transpose_top(a,b);for(int i=0;i<64;i++){int idx=(i%16)*4+i/16;if(b[i]!=a[idx]){std::cerr<<"FAIL "<<t<<" "<<i<<std::endl;return 1;}}}std::cout<<"PASS 5 inputs 320 outputs"<<std::endl;return 0;}
