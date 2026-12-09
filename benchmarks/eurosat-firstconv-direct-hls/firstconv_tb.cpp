#include "firstconv.hpp"
#include <fstream>
#include <iostream>
#include <vector>

template <typename T>
bool read_exact(const char* path, std::vector<T>& v) {
    std::ifstream f(path, std::ios::binary);
    return bool(f.read(reinterpret_cast<char*>(v.data()), v.size() * sizeof(T)))
        && f.peek() == std::ifstream::traits_type::eof();
}

int main() {
    std::vector<int8_t> x(IN_C * IN_H * IN_W), w(OUT_C * IN_C * K * K);
    std::vector<int32_t> expected(OUT_C * OUT_H * OUT_W), actual(expected.size(), 0);
    if (!read_exact("input.bin", x) || !read_exact("weight.bin", w)
        || !read_exact("expected.bin", expected)) {
        std::cerr << "FAIL: missing or incorrectly sized fixture\n";
        return 1;
    }
    euro_firstconv(x.data(), w.data(), actual.data());
    size_t mismatches = 0;
    for (size_t i = 0; i < expected.size(); ++i) {
        if (actual[i] != expected[i]) {
            if (mismatches < 5) std::cerr << "mismatch " << i << ": " << actual[i] << " != " << expected[i] << "\n";
            ++mismatches;
        }
    }
    if (mismatches) {
        std::cerr << "FAIL: " << mismatches << " output mismatches\n";
        return 1;
    }
    std::cout << "PASS: " << expected.size() << " exact int32 output values\n";
    return 0;
}
