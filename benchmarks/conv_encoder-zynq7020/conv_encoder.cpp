#include <ap_int.h>
void conv_encoder(ap_uint<6> state, ap_uint<1> input_bit, ap_uint<6>* next_state, ap_uint<2>* code) {
#pragma HLS INTERFACE ap_none port=state
#pragma HLS INTERFACE ap_none port=input_bit
#pragma HLS INTERFACE ap_vld port=next_state
#pragma HLS INTERFACE ap_vld port=code
 ap_uint<7> reg=(ap_uint<7>(state)<<1)|input_bit;
 ap_uint<7> a=reg & 0171, b=reg & 0133;
 ap_uint<1> pa=0,pb=0;
 for(int i=0;i<7;++i) { pa ^= a[i]; pb ^= b[i]; }
 *next_state=reg & 63;
 *code=(ap_uint<2>(pa)<<1)|pb;
}
