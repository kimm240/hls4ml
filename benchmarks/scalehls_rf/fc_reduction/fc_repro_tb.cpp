#include <ap_int.h>
#include <iostream>
void fc_repro(ap_int<32>[16],ap_int<32>[176],ap_int<32>[11],ap_int<32>[11]);
int main(){ap_int<32>x[16],w[176],b[11],y[11];for(int t=0;t<100;t++){for(int i=0;i<16;i++)x[i]=(i*3+t)%17-8;for(int i=0;i<176;i++)w[i]=(i*7+t*3)%19-9;for(int i=0;i<11;i++)b[i]=i*5-t;fc_repro(x,w,b,y);for(int o=0;o<11;o++){int ref=b[o].to_int();for(int i=0;i<16;i++)ref+=x[i].to_int()*w[i*11+o].to_int();if(y[o].to_int()!=ref){std::cerr<<"FAIL test="<<t<<" output="<<o<<" got="<<y[o]<<" expected="<<ref<<"\n";return 1;}}}std::cout<<"PASS 1100 outputs\n";}
