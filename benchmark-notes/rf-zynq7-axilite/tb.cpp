#include "rf_integer8.hpp"
#include <fstream>
#include <iostream>
int main() {
    std::ifstream f("fixtures.txt");
    if (!f) return 2;
    for (int sample = 0; sample < 5; ++sample) {
        ap_int<8> input[256]; ap_int<32> output[11];
        for (int i = 0; i < 256; ++i) { int v; if (!(f >> v)) return 3; input[i] = v; }
        int expected[11]; for (int i = 0; i < 11; ++i) if (!(f >> expected[i])) return 4;
        rf_integer8(input, output);
        for (int i = 0; i < 11; ++i) if (output[i].to_int() != expected[i]) {
            std::cerr << "Mismatch sample=" << sample << " output=" << i << " got=" << output[i] << " expected=" << expected[i] << "\n";
            return 1;
        }
    }
    std::cout << "PASS: 5 samples, all 55 integer outputs matched QONNX" << std::endl;
    return 0;
}
