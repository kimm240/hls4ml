#include <ap_int.h>
#include <cstdio>
void probe(ap_int<32> x[256], ap_int<16> y[1]);
int main() {
 ap_int<32> x[256];ap_int<16> y[1];for(int i=0;i<256;i++) x[i]=i-128;
 probe(x,y);if(y[0]!=-128){printf("FAIL %d\n",int(y[0]));return 1;}
 puts("C_TEST_PASS");return 0;
}
