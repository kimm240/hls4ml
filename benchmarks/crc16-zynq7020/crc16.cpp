#include <ap_int.h>
void crc16(ap_uint<16> state, ap_uint<8> data, ap_uint<16>* result){
#pragma HLS INTERFACE ap_none port=state
#pragma HLS INTERFACE ap_none port=data
#pragma HLS INTERFACE ap_vld port=result
 ap_uint<16> x=state ^ (ap_uint<16>(data)<<8);
 for(int i=0;i<8;i++){bool msb=x[15];x<<=1;if(msb)x^=0x1021;}
 *result=x;
}
