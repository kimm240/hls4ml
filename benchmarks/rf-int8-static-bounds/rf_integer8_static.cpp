#include "rf_integer8.hpp"
#include "weights.h"
#include <cstdint>

static int16_t threshold(int32_t x, const int32_t* t, int offset) {
    unsigned low = 0, high = 255;
    for (unsigned iteration = 0; iteration < 8; ++iteration) {
        if (low < high) {
            unsigned mid = (low + high) / 2;
            if (x >= t[mid]) low = mid + 1; else high = mid;
        }
    }
    return int16_t(int(low) + offset);
}
template <int CHANNELS>
static void conv(const int16_t in[][128], int16_t out[8][128],
                 const int8_t* weights, const int32_t* ts, int offset) {
    for (int oc = 0; oc < 8; ++oc) {
        for (int pos = 0; pos < 128; ++pos) {
            int32_t sum = 0;
            for (int ic = 0; ic < CHANNELS; ++ic) {
                for (int k = 0; k < 3; ++k) {
                    int p = pos + k - 1;
                    if (p >= 0 && p < 128) sum += int32_t(in[ic][p]) * weights[(oc*CHANNELS+ic)*3+k];
                }
            }
            out[oc][pos] = threshold(sum, ts + oc*255, offset);
        }
    }
}
static void residual(int16_t branch[8][128], const int16_t skip[8][128],
                     const int32_t* skip_th, const int32_t* sum_th, int16_t out[8][128]) {
    for (int c = 0; c < 8; ++c) {
        for (int pos = 0; pos < 128; ++pos) {
            int16_t s = threshold(skip[c][pos], skip_th, 0);
            out[c][pos] = threshold(int32_t(branch[c][pos]) + s, sum_th, 0);
        }
    }
}
void rf_integer8(const ap_int<8> input[256], ap_int<32> output[11]) {
    #pragma HLS INTERFACE m_axi port=input offset=slave bundle=gmem_in depth=256
    #pragma HLS INTERFACE m_axi port=output offset=slave bundle=gmem_out depth=11
    #pragma HLS INTERFACE s_axilite port=input bundle=control
    #pragma HLS INTERFACE s_axilite port=output bundle=control
    #pragma HLS INTERFACE s_axilite port=return bundle=control
    int16_t inp[2][128], head[8][128], a[8][128], b[8][128], r1[8][128], r2[8][128];
    for (int c = 0; c < 2; ++c) for (int p = 0; p < 128; ++p) inp[c][p] = input[c*128+p].to_int();
    conv<2>(inp, head, head_w, head_th, 0);
    conv<8>(head, a, res1_c1_w, res1_c1_th, 0);
    conv<8>(a, b, res1_c2_w, res1_c2_th, -128);
    residual(b, head, res1_skip_th, res1_th, r1);
    conv<8>(r1, a, res2_c1_w, res2_c1_th, 0);
    conv<8>(a, b, res2_c2_w, res2_c2_th, -128);
    residual(b, r1, res2_skip_th, res2_th, r2);
    for (int o = 0; o < 11; ++o) {
        int32_t sum = fc_bias[o];
        for (int c = 0; c < 8; ++c) for (int p = 0; p < 128; ++p)
            sum += int32_t(r2[c][p]) * fc_weight[(c*128+p)*11+o];
        output[o] = sum;
    }
}
