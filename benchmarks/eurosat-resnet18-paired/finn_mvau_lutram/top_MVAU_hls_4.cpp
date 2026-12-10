
#define AP_INT_MAX_W 32
#include "tensor.hpp"

#include "activations.hpp"
#include "mvau.hpp"
#include "thresh.h"

static constexpr unsigned MW1 = 1152;
            static constexpr unsigned MH1 = 128;
            static constexpr unsigned SIMD1 = 4;
            static constexpr unsigned PE1 = 1;

void MVAU_hls_4(hls::stream<tensor<ap_uint<8>,1,4>> &in0_V, hls::stream<tensor<ap_int<8>,1,4>> &in1_V, hls::stream<tensor<ap_uint<8>,1,1>> &out0_V)
{
#pragma HLS INTERFACE axis port=in0_V
#pragma HLS INTERFACE axis port=out0_V
#pragma HLS INTERFACE ap_ctrl_none port=return
#pragma HLS DATAFLOW disable_start_propagation
#pragma HLS INTERFACE axis port=in1_V
#pragma HLS array_partition variable=threshs.m_thresholds complete dim=1
#pragma HLS array_reshape variable=threshs.m_thresholds complete dim=3
#pragma HLS bind_storage variable=threshs.m_thresholds type=rom_1p impl=lutram
Matrix_Vector_Activate_Stream_Batch<MW1, MH1, SIMD1, PE1>
                (in0_V, out0_V, in1_V, threshs, ap_resource_lut());
}
