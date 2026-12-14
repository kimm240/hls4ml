#include <cmath>
#include <cstdio>
#include "firmware/nnet_utils/nnet_conv2d.h"
template<unsigned NI,unsigned NO> struct Mult : nnet::dense_config {
 static const unsigned n_in=NI,n_out=NO;
 typedef float accum_t;typedef float bias_t;typedef float weight_t;
 template<class X,class Y> using product=nnet::product::mult<X,Y>;
};
template<class T,class C> struct Buffer {
 static void fill_buffer(T *data,T buf[1][C::n_chan],unsigned){for(unsigned i=0;i<C::n_chan;i++)buf[0][i]=data[i];}
};
template<unsigned NI,unsigned NO,unsigned RF> struct Config : nnet::conv2d_config {
 static const unsigned in_height=1,in_width=1,n_chan=NI,filt_height=1,filt_width=1,n_filt=NO,out_height=1,out_width=1;
 static const unsigned reuse_factor=RF,n_pixels=1,n_partitions=1;
 typedef float accum_t;typedef float bias_t;typedef float weight_t;
 typedef Mult<NI,NO> mult_config;
 template<class T,class C> using fill_buffer=Buffer<T,C>;
};

extern "C" void conv_top(float x[6], float w[48], float b[8], float out[8]) {
 #pragma HLS INTERFACE ap_memory port=x
 #pragma HLS INTERFACE ap_memory port=w
 #pragma HLS INTERFACE ap_memory port=b
 #pragma HLS INTERFACE ap_memory port=out
 #pragma HLS INTERFACE s_axilite port=return
 nnet::conv_2d_resource_cl<float,float,Config<6,8,48>>(x,out,w,b);
}
