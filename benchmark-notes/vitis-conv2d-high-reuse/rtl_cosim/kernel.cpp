#include "config.hpp"
extern "C" void conv_test(int input[6], int weights[48], int bias[8], int output[8]) {
    nnet::conv_2d_resource_cl<int,int,Conf<6,8,12>>(input,output,weights,bias);
}
