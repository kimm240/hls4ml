#include <cmath>
#include <cstdio>
#include "nnet_utils/nnet_conv2d.h"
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
template<unsigned NI,unsigned NO,unsigned RF> bool run() {
 float x[NI],w[NI*NO],bias[NO],out[NO];
 for(unsigned i=0;i<NI;i++)x[i]=float(int(i)-2)*0.25f;
 for(unsigned o=0;o<NO;o++){bias[o]=float(o)*0.125f;for(unsigned i=0;i<NI;i++)w[o*NI+i]=float(int((o*NI+i)%13)-6)*0.0625f;}
 nnet::conv_2d_resource_cl<float,float,Config<NI,NO,RF>>(x,out,w,bias);
 bool ok=true;float maxerr=0;
 for(unsigned o=0;o<NO;o++){float y=bias[o];for(unsigned i=0;i<NI;i++)y+=x[i]*w[o*NI+i];float err=std::abs(y-out[o]);if(!std::isfinite(out[o])||err>1e-5f)ok=false;if(err>maxerr)maxerr=err;}
 std::printf("NI=%u NO=%u RF=%u %s max_error=%g\n",NI,NO,RF,ok?"PASS":"FAIL",maxerr);return ok;
}
int main(){bool ok=true;ok=run<6,8,3>()&&ok;ok=run<6,8,6>()&&ok;ok=run<6,8,12>()&&ok;ok=run<6,8,48>()&&ok;ok=run<24,8,48>()&&ok;return ok?0:1;}
