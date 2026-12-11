#include <ap_int.h>
#include <cstdio>
void probe(ap_int<8> x[256],ap_int<8> y[256]);
int main(){
 for(int t=0;t<2;t++){
  ap_int<8> x[256],y[256];
  for(int i=0;i<256;i++) x[i]=t?127-i:i-128;
  probe(x,y);
  for(int i=0;i<256;i++) if(y[i]!=x[i]){printf("FAIL case=%d index=%d\n",t,i);return 1;}
 }
 puts("PASS_2_FRAMES_512_VALUES");return 0;
}
