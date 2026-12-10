#include "rf_integer8.hpp"
#include <iostream>
int main() {
    while (true) {
        ap_int<8> input[256]; ap_int<32> output[11];
        int value;
        if (!(std::cin >> value)) break;
        input[0] = value;
        for (int i = 1; i < 256; ++i) {
            if (!(std::cin >> value)) return 2;
            input[i] = value;
        }
        rf_integer8(input, output);
        for (int i = 0; i < 11; ++i) std::cout << output[i].to_int() << (i == 10 ? '\n' : ' ');
    }
    return 0;
}
