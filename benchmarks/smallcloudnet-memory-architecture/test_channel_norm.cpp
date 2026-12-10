#include <ap_fixed.h>
#include <cstdint>
#include <iostream>
#include <vector>
#include "nnet_utils/nnet_batchnorm.h"

using data_t = ap_fixed<16, 6>;
using result_t = ap_fixed<33, 13>;

template <unsigned C, unsigned S> struct expanded_config : nnet::batchnorm_config {
    static const unsigned n_in = C * S;
    static const int n_filt = -1;
    static const unsigned n_scale_bias = n_in;
    static const unsigned reuse_factor = 256;
    static const unsigned multiplier_limit = 1;
    typedef data_t scale_t;
    typedef data_t bias_t;
    template <class X, class Y> using product = nnet::product::mult<X, Y>;
};
template <unsigned C, unsigned S> struct compact_config : expanded_config<C, S> {
    static const unsigned n_scale_bias = C;
    static const unsigned spatial_size = S;
};

template <unsigned C, unsigned S> bool check() {
    std::vector<data_t> input(C*S), full_scale(C*S), full_bias(C*S), scale(C), bias(C);
    std::vector<result_t> expanded(C*S), compact(C*S);
    uint32_t state = 241;
    for (unsigned c = 0; c < C; ++c) {
        scale[c] = (int(c % 17) - 8) * 0.125;
        bias[c] = (int(c % 11) - 5) * 0.0625;
        for (unsigned i = 0; i < S; ++i) {
            state = state * 1664525u + 1013904223u;
            input[c*S+i] = (int((state >> 16) & 65535) - 32768) / 1024.0;
            full_scale[c*S+i] = scale[c];
            full_bias[c*S+i] = bias[c];
        }
    }
    nnet::normalize<data_t,result_t,expanded_config<C,S>>(input.data(), expanded.data(), full_scale.data(), full_bias.data());
    nnet::normalize_channel_first<data_t,result_t,compact_config<C,S>>(input.data(), compact.data(), scale.data(), bias.data());
    unsigned mismatch = 0;
    for (unsigned i = 0; i < C*S; ++i) mismatch += expanded[i] != compact[i];
    std::cout << "channels=" << C << " spatial=" << S << " mismatches=" << mismatch << '\n';
    return mismatch == 0;
}
int main() {
    bool ok = check<4,7>();
    ok &= check<64,1024>();
    ok &= check<128,256>();
    ok &= check<256,64>();
    return ok ? 0 : 1;
}
