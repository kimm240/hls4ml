#include <ap_int.h>
void sobel(ap_uint<8> p0, ap_uint<8> p1, ap_uint<8> p2, ap_uint<8> p3, ap_uint<8> p5, ap_uint<8> p6, ap_uint<8> p7, ap_uint<8> p8, ap_uint<11> *out) {
#pragma HLS INTERFACE ap_none port=p0
#pragma HLS INTERFACE ap_none port=p1
#pragma HLS INTERFACE ap_none port=p2
#pragma HLS INTERFACE ap_none port=p3
#pragma HLS INTERFACE ap_none port=p5
#pragma HLS INTERFACE ap_none port=p6
#pragma HLS INTERFACE ap_none port=p7
#pragma HLS INTERFACE ap_none port=p8
#pragma HLS INTERFACE ap_vld port=out
  int gx = (int)p2 + 2*(int)p5 + (int)p8 - (int)p0 - 2*(int)p3 - (int)p6;
  int gy = (int)p6 + 2*(int)p7 + (int)p8 - (int)p0 - 2*(int)p1 - (int)p2;
  *out = (gx < 0 ? -gx : gx) + (gy < 0 ? -gy : gy);
}
