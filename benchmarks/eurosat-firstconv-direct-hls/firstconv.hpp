#ifndef EURO_FIRSTCONV_HPP
#define EURO_FIRSTCONV_HPP
#include <cstdint>
constexpr int IN_C = 3, IN_H = 224, IN_W = 224;
constexpr int OUT_C = 64, OUT_H = 112, OUT_W = 112, K = 7;
void euro_firstconv(const int8_t* input, const int8_t* weight, int32_t* output);
#endif
