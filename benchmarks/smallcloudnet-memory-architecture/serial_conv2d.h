#ifndef NNET_CONV2D_LATENCY_H_
#define NNET_CONV2D_LATENCY_H_

#include "nnet_common.h"
#include "nnet_mult.h"
#include <cstdlib>

namespace nnet {
template <class data_T, class res_T, typename CONFIG_T>
void conv_2d_latency_cl(
    data_T data[CONFIG_T::in_height * CONFIG_T::in_width * CONFIG_T::n_chan],
    res_T res[CONFIG_T::out_height * CONFIG_T::out_width * CONFIG_T::n_filt],
    typename CONFIG_T::weight_t weights[CONFIG_T::filt_height * CONFIG_T::filt_width * CONFIG_T::n_chan * CONFIG_T::n_filt],
    typename CONFIG_T::bias_t biases[CONFIG_T::n_filt]) {
    constexpr unsigned n_in = CONFIG_T::filt_height * CONFIG_T::filt_width * CONFIG_T::n_chan;
    constexpr unsigned n_out = CONFIG_T::n_filt;
    data_T data_buf[CONFIG_T::n_pixels][n_in];
    for (unsigned part = 0; part < CONFIG_T::n_partitions; ++part) {
        CONFIG_T::template fill_buffer<data_T, CONFIG_T>::fill_buffer(data, data_buf, part);
        for (unsigned pixel = 0; pixel < CONFIG_T::n_pixels; ++pixel) {
            for (unsigned out = 0; out < n_out; ++out) {
                typename CONFIG_T::accum_t acc = init<data_T, typename CONFIG_T::mult_config>(biases[out]);
                for (unsigned in = 0; in < n_in; ++in) {
                    typename CONFIG_T::accum_t product = product_after_init<data_T, typename CONFIG_T::mult_config>(
                        data_buf[pixel][in], weights[in * n_out + out]);
                    acc += product;
                }
                res[part * CONFIG_T::n_pixels * n_out + pixel * n_out + out] =
                    cast<data_T, res_T, typename CONFIG_T::mult_config>(acc);
            }
        }
    }
}
} // namespace nnet
#endif
