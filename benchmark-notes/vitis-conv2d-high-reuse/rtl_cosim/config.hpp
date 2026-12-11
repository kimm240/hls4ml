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
