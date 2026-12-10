void nonaffine(const int input[16], const int table[256], int output[16]) {
    for (int i = 0; i < 16; ++i) {
        unsigned idx = ((unsigned)input[i]) & 255u;
        output[i] = table[idx] + input[i];
    }
}
