#include <ap_int.h>
#include "nnet_utils/nnet_transpose.h"
struct config { static const unsigned dims=3,N=64;static const unsigned *const from_shape,*const to_shape,*const perm,*const perm_strides;};
unsigned shape_in[3]={1,16,4},shape_out[3]={4,1,16},permutation[3]={2,0,1},strides[3]={1,64,4};
const unsigned *const config::from_shape=shape_in,*const config::to_shape=shape_out,*const config::perm=permutation,*const config::perm_strides=strides;
extern "C" void transpose_top(ap_int<16> a[64],ap_int<16> b[64]) {
#pragma HLS ARRAY_PARTITION variable=a complete dim=0
#pragma HLS ARRAY_PARTITION variable=b complete dim=0
nnet::transpose<ap_int<16>,ap_int<16>,config>(a,b);
}
