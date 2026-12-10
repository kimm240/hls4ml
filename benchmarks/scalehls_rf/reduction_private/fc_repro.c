void fc_repro(const int x[16], const int w[176], const int bias[11], int y[11]) {
    for (int o=0; o<11; ++o) {
        int sum=bias[o];
        for (int i=0; i<16; ++i) sum+=x[i]*w[i*11+o];
        y[o]=sum;
    }
}
