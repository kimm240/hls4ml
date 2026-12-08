#include <ap_int.h>
#include <cstdio>
void conv_encoder(ap_uint<6>,ap_uint<1>,ap_uint<6>*,ap_uint<2>*);
int main(){for(int s=0;s<64;s++)for(int bit=0;bit<2;bit++){int r=(s<<1)|bit;int p0=((r>>6)^(r>>5)^(r>>4)^(r>>3)^r)&1;int p1=((r>>6)^(r>>4)^(r>>3)^(r>>1)^r)&1;ap_uint<6> next;ap_uint<2> code;conv_encoder(s,bit,&next,&code);if(next!=(r&63)||code!=((p0<<1)|p1)){puts("mismatch");return 1;}}puts("all 128 state/input combinations passed");return 0;}
