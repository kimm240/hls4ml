#include <ap_int.h>
#include <complex>
#include <cstdio>
#include <cmath>
void fft4(ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<16>,ap_int<19>*,ap_int<19>*,ap_int<19>*,ap_int<19>*,ap_int<19>*,ap_int<19>*,ap_int<19>*,ap_int<19>*);
int main(){unsigned s=1234567;for(int t=0;t<256;t++){int v[8];for(int i=0;i<8;i++){s=s*1664525u+1013904223u;v[i]=(short)(s>>16);}ap_int<19> a[8];fft4(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],&a[0],&a[1],&a[2],&a[3],&a[4],&a[5],&a[6],&a[7]);for(int k=0;k<4;k++){std::complex<double> ref(0,0);for(int n=0;n<4;n++){double z=-2*acos(-1.)*k*n/4;ref+=std::complex<double>(v[2*n],v[2*n+1])*std::complex<double>(cos(z),sin(z));}if((int)a[k*2]!=(int)llround(ref.real())||(int)a[k*2+1]!=(int)llround(ref.imag())){printf("mismatch %d %d\n",t,k);return 1;}}}puts("256 4-point transforms passed against floating DFT");return 0;}
