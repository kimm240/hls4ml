#include <cstdint>
#include <iostream>
extern "C" void rf_integer8(const int8_t*, int32_t*);
int main() {
    int8_t x[256]; int32_t y[11]; int v;
    for (int i=0;i<256;++i) { if (!(std::cin >> v)) return 2; x[i]=v; }
    rf_integer8(x,y);
    for (int i=0;i<11;++i) std::cout << y[i] << " ";
    std::cout << std::endl;
}
