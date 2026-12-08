#include <ap_int.h>
#include <cstdio>
void crc16(ap_uint<16>,ap_uint<8>,ap_uint<16>*);
int main(){unsigned crc=0xffff;const char *s="123456789";for(int i=0;i<9;i++){ap_uint<16> out;crc16(crc,(unsigned char)s[i],&out);crc=out;}if(crc!=0x29b1){printf("check failed %04x\n",crc);return 1;}puts("CRC-16/CCITT-FALSE check vector passed (29b1)");return 0;}
