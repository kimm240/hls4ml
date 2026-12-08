#include <ap_int.h>
#include <cstdio>
void sobel(ap_uint<8>,ap_uint<8>,ap_uint<8>,ap_uint<8>,ap_uint<8>,ap_uint<8>,ap_uint<8>,ap_uint<8>,ap_uint<11>*);
int main(){ unsigned s=1234567; for(int t=0;t<1000;t++){ int p[9];for(int i=0;i<9;i++){s=s*1664525u+1013904223u;p[i]=s>>24;} int x=p[2]+2*p[5]+p[8]-p[0]-2*p[3]-p[6],y=p[6]+2*p[7]+p[8]-p[0]-2*p[1]-p[2]; int ref=(x<0?-x:x)+(y<0?-y:y); ap_uint<11> out; sobel(p[0],p[1],p[2],p[3],p[5],p[6],p[7],p[8],&out);if(out!=ref){printf("mismatch %d %d\n",(int)out,ref);return 1;}} puts("1000 random windows passed");return 0;}
