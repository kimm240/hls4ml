#include <cmath>
#include <cstdio>
#include "ap_fixed.h"
#include "nnet_utils/nnet_conv2d.h"
template<class T,unsigned NI,unsigned NO> struct Mult : nnet::dense_config {
 static const unsigned n_in=NI,n_out=NO;
 typedef T accum_t;typedef T bias_t;typedef T weight_t;
 template<class X,class Y> using product=nnet::product::mult<X,Y>;
};
template<class T,class C> struct Buffer {
 static void fill_buffer(T *data,T buf[C::n_pixels][C::n_chan],unsigned part){
  for(unsigned j=0;j<C::n_pixels;j++)for(unsigned i=0;i<C::n_chan;i++)buf[j][i]=data[(part*C::n_pixels+j)*C::n_chan+i];
 }
};
template<class T,unsigned NI,unsigned NO,unsigned RF,unsigned NP> struct Config : nnet::conv2d_config {
 static const unsigned in_height=1,in_width=2*NP,n_chan=NI,filt_height=1,filt_width=1,n_filt=NO,out_height=1,out_width=2*NP;
 static const unsigned reuse_factor=RF,n_pixels=NP,n_partitions=2;
 typedef T accum_t;typedef T bias_t;typedef T weight_t;typedef Mult<T,NI,NO> mult_config;
 template<class X,class C> using fill_buffer=Buffer<X,C>;
};
template<class T,unsigned NI,unsigned NO,unsigned RF,unsigned NP> bool run(const char* type) {
 T x[2*NP*NI],w[NI*NO],bias[NO],out[2*NP*NO];
 for(unsigned k=0;k<2*NP*NI;k++)x[k]=float(int(k%9)-4)*0.125f;
 for(unsigned o=0;o<NO;o++){bias[o]=float(int(o)-3)*0.125f;for(unsigned i=0;i<NI;i++)w[o*NI+i]=float(int((o*NI+i)%13)-6)*0.0625f;}
 nnet::conv_2d_resource_cl<T,T,Config<T,NI,NO,RF,NP>>(x,out,w,bias);
 bool ok=true;double maxerr=0;
 for(unsigned p=0;p<2*NP;p++)for(unsigned o=0;o<NO;o++){
  double y=double(bias[o]);for(unsigned i=0;i<NI;i++)y+=double(x[p*NI+i])*double(w[o*NI+i]);
  double value=double(out[p*NO+o]);double err=std::abs(y-value);
  if(!std::isfinite(value)||err>1e-4)ok=false;if(err>maxerr)maxerr=err;
 }
 std::printf("%s NI=%u NO=%u RF=%u pixels_per_partition=%u %s max_error=%g\n",type,NI,NO,RF,NP,ok?"PASS":"FAIL",maxerr);return ok;
}
int main(){
 bool ok=true;
 ok=run<float,6,8,3,3>("float")&&ok;ok=run<float,6,8,6,3>("float")&&ok;
 ok=run<float,6,8,7,3>("float")&&ok;ok=run<float,6,8,12,3>("float")&&ok;
 ok=run<float,6,8,48,3>("float")&&ok;ok=run<float,6,8,64,3>("float")&&ok;
 ok=run<float,24,8,48,2>("float")&&ok;ok=run<float,3,5,15,2>("float")&&ok;
 using fixed=ap_fixed<24,10>;
 ok=run<fixed,6,8,6,2>("fixed")&&ok;ok=run<fixed,6,8,12,2>("fixed")&&ok;
 ok=run<fixed,6,8,48,2>("fixed")&&ok;ok=run<fixed,24,8,48,2>("fixed")&&ok;
 return ok?0:1;
}
