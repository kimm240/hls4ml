#include "firstconv.hpp"

void euro_firstconv(const int8_t* input, const int8_t* weight, int32_t* output) {
#pragma HLS INTERFACE m_axi port=input offset=slave bundle=gmem_in depth=150528
#pragma HLS INTERFACE m_axi port=weight offset=slave bundle=gmem_weight depth=9408
#pragma HLS INTERFACE m_axi port=output offset=slave bundle=gmem_out depth=802816
#pragma HLS INTERFACE s_axilite port=input bundle=control
#pragma HLS INTERFACE s_axilite port=weight bundle=control
#pragma HLS INTERFACE s_axilite port=output bundle=control
#pragma HLS INTERFACE s_axilite port=return bundle=control
    for (int oc = 0; oc < OUT_C; ++oc) {
        for (int oh = 0; oh < OUT_H; ++oh) {
            for (int ow = 0; ow < OUT_W; ++ow) {
                int32_t sum = 0;
                for (int ic = 0; ic < IN_C; ++ic) {
                    for (int kh = 0; kh < K; ++kh) {
                        for (int kw = 0; kw < K; ++kw) {
                            const int ih = oh * 2 + kh - 3;
                            const int iw = ow * 2 + kw - 3;
                            if (ih >= 0 && ih < IN_H && iw >= 0 && iw < IN_W) {
                                const int xi = (ic * IN_H + ih) * IN_W + iw;
                                const int wi = ((oc * IN_C + ic) * K + kh) * K + kw;
                                sum += int32_t(input[xi]) * int32_t(weight[wi]);
                            }
                        }
                    }
                }
                output[(oc * OUT_H + oh) * OUT_W + ow] = sum;
            }
        }
    }
}
