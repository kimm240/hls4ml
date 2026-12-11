#include <iostream>
extern "C" void conv_test(int input[6], int weights[48], int bias[8], int output[8]);
int main() {
    for(int t=0;t<20;t++) {
        int input[6], weights[48], bias[8], output[8];
        for(int i=0;i<6;i++) input[i]=(t*11+i*7)%19-9;
        for(int o=0;o<8;o++) {bias[o]=o-3;for(int i=0;i<6;i++)weights[o*6+i]=(t*5+o*7+i*3)%17-8;}
        conv_test(input,weights,bias,output);
        for(int o=0;o<8;o++) {int expected=bias[o];for(int i=0;i<6;i++)expected+=input[i]*weights[o*6+i];
            if(output[o]!=expected) {std::cerr<<"Mismatch sample="<<t<<" channel="<<o<<" got="<<output[o]<<" expected="<<expected<<"\n";return 1;}}
    }
    std::cout<<"PASS 20 samples, 160 outputs"<<std::endl;return 0;
}
