#include <ap_fixed.h>
using scalar=ap_fixed<32,16>;
using accumulator=ap_fixed<64,32>;
static void conv(const scalar x[8][128],scalar y[8][128],const scalar *w,const scalar *b,int input_channels) {
 for(int o=0;o<8;o++) for(int t=0;t<128;t++) {
  accumulator sum=b[o];
  for(int i=0;i<input_channels;i++) for(int k=0;k<3;k++) {
#pragma HLS PIPELINE II=1
   int u=t+k-1;
   if(u>=0 && u<128) sum+=x[i][u]*w[(o*input_channels+i)*3+k];
  }
  y[o][t]=sum;
 }
}
extern "C" void rf_resnet(const scalar *input,const scalar *weights,scalar *output) {
#pragma HLS INTERFACE m_axi port=input offset=slave bundle=gmem0 depth=256
#pragma HLS INTERFACE m_axi port=weights offset=slave bundle=gmem1 depth=955
#pragma HLS INTERFACE m_axi port=output offset=slave bundle=gmem2 depth=11
#pragma HLS INTERFACE s_axilite port=input bundle=control
#pragma HLS INTERFACE s_axilite port=weights bundle=control
#pragma HLS INTERFACE s_axilite port=output bundle=control
#pragma HLS INTERFACE s_axilite port=return bundle=control
 scalar a[8][128],b[8][128],c[8][128];
 for(int i=0;i<2;i++) for(int t=0;t<128;t++) a[i][t]=input[i*128+t];
 conv(a,b,weights,weights+48,2);
 for(int i=0;i<8;i++) for(int t=0;t<128;t++) a[i][t]=b[i][t]>0?b[i][t]:scalar(0);
 for(int block=0;block<2;block++) {
  int base=56+block*400;
  conv(a,b,weights+base,weights+base+192,8);
  for(int i=0;i<8;i++) for(int t=0;t<128;t++) b[i][t]=b[i][t]>0?b[i][t]:scalar(0);
  conv(b,c,weights+base+200,weights+base+392,8);
  for(int i=0;i<8;i++) for(int t=0;t<128;t++) {
   scalar s=scalar(a[i][t]+c[i][t]);a[i][t]=s>0?s:scalar(0);
  }
 }
 scalar avg[8];
 for(int i=0;i<8;i++) { accumulator s=0;for(int t=0;t<128;t++) s+=a[i][t];avg[i]=s/128; }
 for(int o=0;o<11;o++) {accumulator s=weights[944+o];for(int i=0;i<8;i++) s+=avg[i]*weights[856+o*8+i];output[o]=s;}
}
