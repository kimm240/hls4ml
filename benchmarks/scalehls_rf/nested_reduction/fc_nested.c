void fc_nested(const int x[12], const int w[132], const int bias[11], int y[11]) {
    for(int o=0;o<11;o++) { int sum=bias[o]; for(int c=0;c<3;c++) for(int i=0;i<4;i++) sum+=x[c*4+i]*w[(c*4+i)*11+o]; y[o]=sum; }
}
