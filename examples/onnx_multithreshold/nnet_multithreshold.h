#ifndef NNET_MULTITHRESHOLD_H_
#define NNET_MULTITHRESHOLD_H_
namespace nnet {
struct multithreshold_config {
    static const unsigned channels=1, spatial=1, threshold_channels=1, steps=1;
    static const int out_bias=0;
    typedef int threshold_t;
};
template<class data_T, class res_T, typename CONFIG_T>
void multithreshold(data_T x[CONFIG_T::channels*CONFIG_T::spatial],
                    res_T y[CONFIG_T::channels*CONFIG_T::spatial],
                    typename CONFIG_T::threshold_t t[CONFIG_T::threshold_channels*CONFIG_T::steps]) {
    for (unsigned c=0; c<CONFIG_T::channels; ++c) {
        const unsigned tc = CONFIG_T::threshold_channels == 1 ? 0 : c;
        for (unsigned i=0; i<CONFIG_T::spatial; ++i) {
            unsigned low=0, high=CONFIG_T::steps;
            while (low<high) {
                unsigned mid=(low+high)/2;
                if (x[c*CONFIG_T::spatial+i] >= t[tc*CONFIG_T::steps+mid]) low=mid+1;
                else high=mid;
            }
            y[c*CONFIG_T::spatial+i]=int(low)+CONFIG_T::out_bias;
        }
    }
}
}
#endif
