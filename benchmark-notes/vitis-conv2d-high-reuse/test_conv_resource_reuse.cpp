#include <iostream>
#include "nnet_utils/nnet_conv2d_resource.h"

template <unsigned N, unsigned M, unsigned R> struct Conf {
    static const unsigned in_height=1, in_width=1, n_chan=N;
    static const unsigned out_height=1, out_width=1, n_filt=M;
    static const unsigned filt_height=1, filt_width=1;
    static const unsigned n_partitions=1, n_pixels=1, reuse_factor=R;
    typedef int weight_t; typedef int bias_t; typedef int accum_t;
    struct mult_config : nnet::dense_config {
        typedef int weight_t; typedef int bias_t; typedef int accum_t;
        static const unsigned n_in=N, n_out=M, reuse_factor=R;
    };
    template<class T, class C> struct Buffer {
        static void fill_buffer(T data[N], T buf[1][N], unsigned) {
            for (unsigned i=0; i<N; ++i) buf[0][i]=data[i];
        }
    };
    template<class T, class C> using fill_buffer = Buffer<T,C>;
};
template<unsigned N, unsigned M, unsigned R> bool run() {
    for(int trial=0; trial<20; ++trial) {
        int data[N], weights[N*M], bias[M], output[M];
        for(unsigned i=0;i<N;++i) data[i]=static_cast<int>((trial*11+i*7)%19)-9;
        for(unsigned o=0;o<M;++o) {
            bias[o]=static_cast<int>(o)-3;
            for(unsigned i=0;i<N;++i) weights[o*N+i]=static_cast<int>((trial*5+o*7+i*3)%17)-8;
        }
        nnet::conv_2d_resource_cl<int,int,Conf<N,M,R>>(data,output,weights,bias);
        for(unsigned o=0;o<M;++o) {
            int expected=bias[o];
            for(unsigned i=0;i<N;++i) expected+=data[i]*weights[o*N+i];
            if(output[o]!=expected) {std::cerr<<"FAIL "<<N<<" "<<M<<" "<<R<<" trial="<<trial<<" output="<<o<<" got="<<output[o]<<" expected="<<expected<<"\n";return false;}
        }
    }
    std::cout<<"PASS "<<N<<" "<<M<<" "<<R<<"\n";return true;
}
int main() {
    bool ok=true;
    ok &= run<6,8,1>(); ok &= run<6,8,2>(); ok &= run<6,8,3>(); ok &= run<6,8,6>(); ok &= run<6,8,12>(); ok &= run<6,8,24>(); ok &= run<6,8,48>();
    ok &= run<4,3,1>(); ok &= run<4,3,2>(); ok &= run<4,3,4>(); ok &= run<4,3,12>();
    ok &= run<9,5,1>(); ok &= run<9,5,3>(); ok &= run<9,5,9>(); ok &= run<9,5,45>();
    return ok?0:1;
}
