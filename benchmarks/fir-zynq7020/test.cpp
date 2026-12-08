#include <ap_int.h>
#include <cstdio>
void fir(ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<32>*);
int main(){unsigned s=1234567;const int c[8]={3,-5,9,16,16,9,-5,3};for(int t=0;t<1000;t++){int x[8],ref=0;for(int i=0;i<8;i++){s=s*1664525u+1013904223u;x[i]=(short)(s>>16);ref+=c[i]*x[i];} ap_int<32> out;fir(x[0],x[1],x[2],x[3],x[4],x[5],x[6],x[7],&out);if(out!=ref){printf("mismatch %d %d\n",(int)out,ref);return 1;}}puts("1000 random windows passed");return 0;}
