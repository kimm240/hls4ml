#include <ap_int.h>
void probe(ap_int<8> x[256], ap_int<8> y[256]) {
#pragma HLS INTERFACE ap_vld port=x
#pragma HLS INTERFACE ap_vld port=y
#pragma HLS ARRAY_RESHAPE variable=x complete dim=0
#pragma HLS ARRAY_RESHAPE variable=y complete dim=0
  for(int i=0;i<256;i++) y[i]=x[i];
}
