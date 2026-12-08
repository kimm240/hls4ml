#include <ap_int.h>
void fir(ap_int<16> x0,ap_int<16> x1,ap_int<16> x2,ap_int<16> x3,ap_int<16> x4,ap_int<16> x5,ap_int<16> x6,ap_int<16> x7,ap_int<32>* out) {
#pragma HLS INTERFACE ap_none port=x0
#pragma HLS INTERFACE ap_none port=x1
#pragma HLS INTERFACE ap_none port=x2
#pragma HLS INTERFACE ap_none port=x3
#pragma HLS INTERFACE ap_none port=x4
#pragma HLS INTERFACE ap_none port=x5
#pragma HLS INTERFACE ap_none port=x6
#pragma HLS INTERFACE ap_none port=x7
#pragma HLS INTERFACE ap_vld port=out
 *out=(int)x0*3+(int)x1*(-5)+(int)x2*9+(int)x3*16+(int)x4*16+(int)x5*9+(int)x6*(-5)+(int)x7*3;
}
