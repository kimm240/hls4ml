#include <ap_int.h>
void probe(ap_int<32> x[256], ap_int<16> y[1]) {
#pragma HLS INTERFACE ap_vld port=x
#pragma HLS INTERFACE ap_vld port=y
#pragma HLS ARRAY_RESHAPE variable=x complete dim=0
  ap_int<16> sum=0;
  for (int i=0;i<256;i++) sum += x[i];
  y[0]=sum;
}
