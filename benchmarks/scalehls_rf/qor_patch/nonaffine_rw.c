void nonaffine_rw(const int input[16], int mem[16], int output[16]) {
  for (int i=0; i<16; ++i) {
    unsigned idx=((unsigned)input[i])&15u;
    mem[idx]=mem[idx]+input[i];
    output[i]=mem[idx];
  }
}
