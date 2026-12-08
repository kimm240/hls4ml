#include <ap_int.h>
void fft4(ap_int<16> r0,ap_int<16> i0,ap_int<16> r1,ap_int<16> i1,ap_int<16> r2,ap_int<16> i2,ap_int<16> r3,ap_int<16> i3,ap_int<19>* R0,ap_int<19>* I0,ap_int<19>* R1,ap_int<19>* I1,ap_int<19>* R2,ap_int<19>* I2,ap_int<19>* R3,ap_int<19>* I3){
#pragma HLS INTERFACE ap_none port=r0
#pragma HLS INTERFACE ap_none port=i0
#pragma HLS INTERFACE ap_none port=r1
#pragma HLS INTERFACE ap_none port=i1
#pragma HLS INTERFACE ap_none port=r2
#pragma HLS INTERFACE ap_none port=i2
#pragma HLS INTERFACE ap_none port=r3
#pragma HLS INTERFACE ap_none port=i3
#pragma HLS INTERFACE ap_vld port=R0
#pragma HLS INTERFACE ap_vld port=I0
#pragma HLS INTERFACE ap_vld port=R1
#pragma HLS INTERFACE ap_vld port=I1
#pragma HLS INTERFACE ap_vld port=R2
#pragma HLS INTERFACE ap_vld port=I2
#pragma HLS INTERFACE ap_vld port=R3
#pragma HLS INTERFACE ap_vld port=I3
 *R0=int(r0)+int(r1)+int(r2)+int(r3); *I0=int(i0)+int(i1)+int(i2)+int(i3);
 *R1=int(r0)+int(i1)-int(r2)-int(i3); *I1=int(i0)-int(r1)-int(i2)+int(r3);
 *R2=int(r0)-int(r1)+int(r2)-int(r3); *I2=int(i0)-int(i1)+int(i2)-int(i3);
 *R3=int(r0)-int(i1)-int(r2)+int(i3); *I3=int(i0)+int(r1)-int(i2)-int(r3);
}
