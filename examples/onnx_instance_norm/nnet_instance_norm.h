#ifndef NNET_INSTANCE_NORM_H_
#define NNET_INSTANCE_NORM_H_
#include "hls_math.h"
#include <cmath>
namespace nnet {
struct instance_norm_config {
    static const unsigned channels = 1, spatial = 1;
    static constexpr float epsilon = 1.e-5f;
    typedef float scale_t;
    typedef float bias_t;
};
template <class data_T, class res_T, typename CONFIG_T>
void instance_norm(data_T x[CONFIG_T::channels * CONFIG_T::spatial], res_T y[CONFIG_T::channels * CONFIG_T::spatial],
                   typename CONFIG_T::scale_t scale[CONFIG_T::channels],
                   typename CONFIG_T::bias_t bias[CONFIG_T::channels]) {
    for (unsigned c = 0; c < CONFIG_T::channels; c++) {
        float sum = 0.0f;
        for (unsigned i = 0; i < CONFIG_T::spatial; i++)
            sum += static_cast<float>(x[c * CONFIG_T::spatial + i]);
        float mean = sum / CONFIG_T::spatial, var = 0.0f;
        for (unsigned i = 0; i < CONFIG_T::spatial; i++) {
            float d = static_cast<float>(x[c * CONFIG_T::spatial + i]) - mean;
            var += d * d;
        }
#ifdef __SYNTHESIS__
        float inv = 1.0f / hls::sqrt(var / CONFIG_T::spatial + CONFIG_T::epsilon);
#else
        float inv = 1.0f / std::sqrt(var / CONFIG_T::spatial + CONFIG_T::epsilon);
#endif
        for (unsigned i = 0; i < CONFIG_T::spatial; i++)
            y[c * CONFIG_T::spatial + i] =
                (static_cast<float>(x[c * CONFIG_T::spatial + i]) - mean) * inv * static_cast<float>(scale[c]) +
                static_cast<float>(bias[c]);
    }
}
} // namespace nnet
#endif
