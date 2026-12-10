#include <iostream>

#include "eurosat_resnet18.h"
#include "parameters.h"


void eurosat_resnet18(
    input_t global_in[3*224*224],
    result_t layer97_out[10]
) {

    // hls-fpga-machine-learning insert IO
    #pragma HLS ARRAY_RESHAPE variable=global_in complete dim=0
    #pragma HLS ARRAY_PARTITION variable=layer97_out complete dim=0
    #pragma HLS INTERFACE ap_vld port=global_in,layer97_out 
    #pragma HLS DATAFLOW

    // hls-fpga-machine-learning insert load weights
#ifndef __SYNTHESIS__
    static bool loaded_weights = false;
    if (!loaded_weights) {
        nnet::load_weights_from_txt<model_default_t, 9408>(w98, "w98.txt");
        nnet::load_weights_from_txt<model_default_t, 64>(b98, "b98.txt");
        nnet::load_weights_from_txt<model_default_t, 36864>(w99, "w99.txt");
        nnet::load_weights_from_txt<model_default_t, 64>(b99, "b99.txt");
        nnet::load_weights_from_txt<model_default_t, 36864>(w100, "w100.txt");
        nnet::load_weights_from_txt<model_default_t, 64>(b100, "b100.txt");
        nnet::load_weights_from_txt<model_default_t, 36864>(w101, "w101.txt");
        nnet::load_weights_from_txt<model_default_t, 64>(b101, "b101.txt");
        nnet::load_weights_from_txt<model_default_t, 36864>(w102, "w102.txt");
        nnet::load_weights_from_txt<model_default_t, 64>(b102, "b102.txt");
        nnet::load_weights_from_txt<model_default_t, 73728>(w103, "w103.txt");
        nnet::load_weights_from_txt<model_default_t, 128>(b103, "b103.txt");
        nnet::load_weights_from_txt<model_default_t, 8192>(w104, "w104.txt");
        nnet::load_weights_from_txt<model_default_t, 128>(b104, "b104.txt");
        nnet::load_weights_from_txt<model_default_t, 147456>(w105, "w105.txt");
        nnet::load_weights_from_txt<model_default_t, 128>(b105, "b105.txt");
        nnet::load_weights_from_txt<model_default_t, 147456>(w106, "w106.txt");
        nnet::load_weights_from_txt<model_default_t, 128>(b106, "b106.txt");
        nnet::load_weights_from_txt<model_default_t, 147456>(w107, "w107.txt");
        nnet::load_weights_from_txt<model_default_t, 128>(b107, "b107.txt");
        nnet::load_weights_from_txt<model_default_t, 294912>(w108, "w108.txt");
        nnet::load_weights_from_txt<model_default_t, 256>(b108, "b108.txt");
        nnet::load_weights_from_txt<model_default_t, 32768>(w109, "w109.txt");
        nnet::load_weights_from_txt<model_default_t, 256>(b109, "b109.txt");
        nnet::load_weights_from_txt<model_default_t, 589824>(w110, "w110.txt");
        nnet::load_weights_from_txt<model_default_t, 256>(b110, "b110.txt");
        nnet::load_weights_from_txt<model_default_t, 589824>(w111, "w111.txt");
        nnet::load_weights_from_txt<model_default_t, 256>(b111, "b111.txt");
        nnet::load_weights_from_txt<model_default_t, 589824>(w112, "w112.txt");
        nnet::load_weights_from_txt<model_default_t, 256>(b112, "b112.txt");
        nnet::load_weights_from_txt<model_default_t, 1179648>(w113, "w113.txt");
        nnet::load_weights_from_txt<model_default_t, 512>(b113, "b113.txt");
        nnet::load_weights_from_txt<model_default_t, 131072>(w114, "w114.txt");
        nnet::load_weights_from_txt<model_default_t, 512>(b114, "b114.txt");
        nnet::load_weights_from_txt<model_default_t, 2359296>(w115, "w115.txt");
        nnet::load_weights_from_txt<model_default_t, 512>(b115, "b115.txt");
        nnet::load_weights_from_txt<model_default_t, 2359296>(w116, "w116.txt");
        nnet::load_weights_from_txt<model_default_t, 512>(b116, "b116.txt");
        nnet::load_weights_from_txt<model_default_t, 2359296>(w117, "w117.txt");
        nnet::load_weights_from_txt<model_default_t, 512>(b117, "b117.txt");
        nnet::load_weights_from_txt<model_default_t, 5120>(w97, "w97.txt");
        nnet::load_weights_from_txt<model_default_t, 10>(b97, "b97.txt");
        loaded_weights = true;    }
#endif
    // ****************************************
    // NETWORK INSTANTIATION
    // ****************************************

    // hls-fpga-machine-learning insert layers

    layer44_t layer44_out[224*224*3];
    #pragma HLS ARRAY_PARTITION variable=layer44_out complete dim=0

    Conv2D_Conv_0_result_t layer98_out[112*112*64];
    #pragma HLS ARRAY_PARTITION variable=layer98_out complete dim=0

    layer46_t layer46_out[112*112*64];
    #pragma HLS ARRAY_PARTITION variable=layer46_out complete dim=0

    layer47_t layer47_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer47_out complete dim=0

    Conv2D_Conv_1_result_t layer99_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer99_out complete dim=0

    layer49_t layer49_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer49_out complete dim=0

    Conv2D_Conv_2_result_t layer100_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer100_out complete dim=0

    Add_0_result_t layer51_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer51_out complete dim=0

    layer52_t layer52_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer52_out complete dim=0

    Conv2D_Conv_3_result_t layer101_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer101_out complete dim=0

    layer54_t layer54_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer54_out complete dim=0

    Conv2D_Conv_4_result_t layer102_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer102_out complete dim=0

    Add_1_result_t layer56_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer56_out complete dim=0

    layer57_t layer57_out[56*56*64];
    #pragma HLS ARRAY_PARTITION variable=layer57_out complete dim=0

    Conv2D_Conv_5_result_t layer103_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer103_out complete dim=0

    Conv2D_Conv_6_result_t layer104_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer104_out complete dim=0

    layer60_t layer60_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer60_out complete dim=0

    Conv2D_Conv_7_result_t layer105_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer105_out complete dim=0

    Add_2_result_t layer62_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer62_out complete dim=0

    layer63_t layer63_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer63_out complete dim=0

    Conv2D_Conv_8_result_t layer106_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer106_out complete dim=0

    layer65_t layer65_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer65_out complete dim=0

    Conv2D_Conv_9_result_t layer107_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer107_out complete dim=0

    Add_3_result_t layer67_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer67_out complete dim=0

    layer68_t layer68_out[28*28*128];
    #pragma HLS ARRAY_PARTITION variable=layer68_out complete dim=0

    Conv2D_Conv_10_result_t layer108_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer108_out complete dim=0

    Conv2D_Conv_11_result_t layer109_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer109_out complete dim=0

    layer71_t layer71_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer71_out complete dim=0

    Conv2D_Conv_12_result_t layer110_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer110_out complete dim=0

    Add_4_result_t layer73_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer73_out complete dim=0

    layer74_t layer74_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer74_out complete dim=0

    Conv2D_Conv_13_result_t layer111_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer111_out complete dim=0

    layer76_t layer76_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer76_out complete dim=0

    Conv2D_Conv_14_result_t layer112_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer112_out complete dim=0

    Add_5_result_t layer78_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer78_out complete dim=0

    layer79_t layer79_out[14*14*256];
    #pragma HLS ARRAY_PARTITION variable=layer79_out complete dim=0

    Conv2D_Conv_15_result_t layer113_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer113_out complete dim=0

    Conv2D_Conv_16_result_t layer114_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer114_out complete dim=0

    layer82_t layer82_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer82_out complete dim=0

    Conv2D_Conv_17_result_t layer115_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer115_out complete dim=0

    Add_6_result_t layer84_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer84_out complete dim=0

    layer85_t layer85_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer85_out complete dim=0

    Conv2D_Conv_18_result_t layer116_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer116_out complete dim=0

    layer87_t layer87_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer87_out complete dim=0

    Conv2D_Conv_19_result_t layer117_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer117_out complete dim=0

    Add_7_result_t layer89_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer89_out complete dim=0

    layer90_t layer90_out[7*7*512];
    #pragma HLS ARRAY_PARTITION variable=layer90_out complete dim=0

    layer91_t layer91_out[512*7*7];
    #pragma HLS ARRAY_PARTITION variable=layer91_out complete dim=0

    layer92_t layer92_out[512];
    #pragma HLS ARRAY_PARTITION variable=layer92_out complete dim=0

    auto& layer93_out = layer92_out;
    nnet::transpose<input_t, layer44_t, config44>(global_in, layer44_out); // generated_0_Transpose

    nnet::conv_2d_cl<layer44_t, Conv2D_Conv_0_result_t, config98>(layer44_out, layer98_out, w98, b98); // Conv2D_Conv_0

    nnet::relu<Conv2D_Conv_0_result_t, layer46_t, ReLU_config46>(layer98_out, layer46_out); // Relu_0

    nnet::pooling2d_cl<layer46_t, layer47_t, config47>(layer46_out, layer47_out); // MaxPool_0

    nnet::conv_2d_cl<layer47_t, Conv2D_Conv_1_result_t, config99>(layer47_out, layer99_out, w99, b99); // Conv2D_Conv_1

    nnet::relu<Conv2D_Conv_1_result_t, layer49_t, ReLU_config49>(layer99_out, layer49_out); // Relu_1

    nnet::conv_2d_cl<layer49_t, Conv2D_Conv_2_result_t, config100>(layer49_out, layer100_out, w100, b100); // Conv2D_Conv_2

    nnet::add<Conv2D_Conv_2_result_t, layer47_t, Add_0_result_t, config51>(layer100_out, layer47_out, layer51_out); // Add_0

    nnet::relu<Add_0_result_t, layer52_t, ReLU_config52>(layer51_out, layer52_out); // Relu_2

    nnet::conv_2d_cl<layer52_t, Conv2D_Conv_3_result_t, config101>(layer52_out, layer101_out, w101, b101); // Conv2D_Conv_3

    nnet::relu<Conv2D_Conv_3_result_t, layer54_t, ReLU_config54>(layer101_out, layer54_out); // Relu_3

    nnet::conv_2d_cl<layer54_t, Conv2D_Conv_4_result_t, config102>(layer54_out, layer102_out, w102, b102); // Conv2D_Conv_4

    nnet::add<Conv2D_Conv_4_result_t, layer52_t, Add_1_result_t, config56>(layer102_out, layer52_out, layer56_out); // Add_1

    nnet::relu<Add_1_result_t, layer57_t, ReLU_config57>(layer56_out, layer57_out); // Relu_4

    nnet::conv_2d_cl<layer57_t, Conv2D_Conv_5_result_t, config103>(layer57_out, layer103_out, w103, b103); // Conv2D_Conv_5

    nnet::pointwise_conv_2d_cl<layer57_t, Conv2D_Conv_6_result_t, config118>(layer57_out, layer104_out, w104, b104); // Conv2D_Conv_6

    nnet::relu<Conv2D_Conv_5_result_t, layer60_t, ReLU_config60>(layer103_out, layer60_out); // Relu_5

    nnet::conv_2d_cl<layer60_t, Conv2D_Conv_7_result_t, config105>(layer60_out, layer105_out, w105, b105); // Conv2D_Conv_7

    nnet::add<Conv2D_Conv_7_result_t, Conv2D_Conv_6_result_t, Add_2_result_t, config62>(layer105_out, layer104_out, layer62_out); // Add_2

    nnet::relu<Add_2_result_t, layer63_t, ReLU_config63>(layer62_out, layer63_out); // Relu_6

    nnet::conv_2d_cl<layer63_t, Conv2D_Conv_8_result_t, config106>(layer63_out, layer106_out, w106, b106); // Conv2D_Conv_8

    nnet::relu<Conv2D_Conv_8_result_t, layer65_t, ReLU_config65>(layer106_out, layer65_out); // Relu_7

    nnet::conv_2d_cl<layer65_t, Conv2D_Conv_9_result_t, config107>(layer65_out, layer107_out, w107, b107); // Conv2D_Conv_9

    nnet::add<Conv2D_Conv_9_result_t, layer63_t, Add_3_result_t, config67>(layer107_out, layer63_out, layer67_out); // Add_3

    nnet::relu<Add_3_result_t, layer68_t, ReLU_config68>(layer67_out, layer68_out); // Relu_8

    nnet::conv_2d_cl<layer68_t, Conv2D_Conv_10_result_t, config108>(layer68_out, layer108_out, w108, b108); // Conv2D_Conv_10

    nnet::pointwise_conv_2d_cl<layer68_t, Conv2D_Conv_11_result_t, config119>(layer68_out, layer109_out, w109, b109); // Conv2D_Conv_11

    nnet::relu<Conv2D_Conv_10_result_t, layer71_t, ReLU_config71>(layer108_out, layer71_out); // Relu_9

    nnet::conv_2d_cl<layer71_t, Conv2D_Conv_12_result_t, config110>(layer71_out, layer110_out, w110, b110); // Conv2D_Conv_12

    nnet::add<Conv2D_Conv_12_result_t, Conv2D_Conv_11_result_t, Add_4_result_t, config73>(layer110_out, layer109_out, layer73_out); // Add_4

    nnet::relu<Add_4_result_t, layer74_t, ReLU_config74>(layer73_out, layer74_out); // Relu_10

    nnet::conv_2d_cl<layer74_t, Conv2D_Conv_13_result_t, config111>(layer74_out, layer111_out, w111, b111); // Conv2D_Conv_13

    nnet::relu<Conv2D_Conv_13_result_t, layer76_t, ReLU_config76>(layer111_out, layer76_out); // Relu_11

    nnet::conv_2d_cl<layer76_t, Conv2D_Conv_14_result_t, config112>(layer76_out, layer112_out, w112, b112); // Conv2D_Conv_14

    nnet::add<Conv2D_Conv_14_result_t, layer74_t, Add_5_result_t, config78>(layer112_out, layer74_out, layer78_out); // Add_5

    nnet::relu<Add_5_result_t, layer79_t, ReLU_config79>(layer78_out, layer79_out); // Relu_12

    nnet::conv_2d_cl<layer79_t, Conv2D_Conv_15_result_t, config113>(layer79_out, layer113_out, w113, b113); // Conv2D_Conv_15

    nnet::pointwise_conv_2d_cl<layer79_t, Conv2D_Conv_16_result_t, config120>(layer79_out, layer114_out, w114, b114); // Conv2D_Conv_16

    nnet::relu<Conv2D_Conv_15_result_t, layer82_t, ReLU_config82>(layer113_out, layer82_out); // Relu_13

    nnet::conv_2d_cl<layer82_t, Conv2D_Conv_17_result_t, config115>(layer82_out, layer115_out, w115, b115); // Conv2D_Conv_17

    nnet::add<Conv2D_Conv_17_result_t, Conv2D_Conv_16_result_t, Add_6_result_t, config84>(layer115_out, layer114_out, layer84_out); // Add_6

    nnet::relu<Add_6_result_t, layer85_t, ReLU_config85>(layer84_out, layer85_out); // Relu_14

    nnet::conv_2d_cl<layer85_t, Conv2D_Conv_18_result_t, config116>(layer85_out, layer116_out, w116, b116); // Conv2D_Conv_18

    nnet::relu<Conv2D_Conv_18_result_t, layer87_t, ReLU_config87>(layer116_out, layer87_out); // Relu_15

    nnet::conv_2d_cl<layer87_t, Conv2D_Conv_19_result_t, config117>(layer87_out, layer117_out, w117, b117); // Conv2D_Conv_19

    nnet::add<Conv2D_Conv_19_result_t, layer85_t, Add_7_result_t, config89>(layer117_out, layer85_out, layer89_out); // Add_7

    nnet::relu<Add_7_result_t, layer90_t, ReLU_config90>(layer89_out, layer90_out); // Relu_16

    nnet::transpose<layer90_t, layer91_t, config91>(layer90_out, layer91_out); // generated_47_Transpose

    nnet::global_pooling2d_cl<layer91_t, layer92_t, config92>(layer91_out, layer92_out); // GlobalAveragePool_0

    nnet::dense<layer92_t, result_t, config97>(layer93_out, layer97_out, w97, b97); // Dense_Gemm_0_matmul

}

