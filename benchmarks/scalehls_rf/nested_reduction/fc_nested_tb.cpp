#include <ap_int.h>
#include <iostream>
void fc_nested(ap_int<32>[12],ap_int<32>[132],ap_int<32>[11],ap_int<32>[11]);
int main(){ap_int<32>x[12],w[132],b[11],y[11];for(int t=0;t<100;t++){for(int i=0;i<12;i++)x[i]=(i*3+t)%17-8;for(int i=0;i<132;i++)w[i]=(i*7+t*3)%19-9;for(int i=0;i<11;i++)b[i]=i*5-t;fc_nested(x,w,b,y);for(int o=0;o<11;o++){int z=b[o].to_int();for(int i=0;i<12;i++)z+=x[i].to_int()*w[i*11+o].to_int();if(y[o].to_int()!=z){std::cerr<<"FAIL t="<<t<<" o="<<o<<" got="<<y[o]<<" expected="<<z<<"\n";return 1;}}}std::cout<<"PASS 1100 outputs\n";}
