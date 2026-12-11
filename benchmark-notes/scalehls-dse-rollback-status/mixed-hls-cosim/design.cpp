//===------------------------------------------------------------*- C++ -*-===//
//
// Automatically generated file for High-level Synthesis (HLS).
//
//===----------------------------------------------------------------------===//

#include <algorithm>
#include <ap_axi_sdata.h>
#include <ap_fixed.h>
#include <ap_int.h>
#include <hls_math.h>
#include <hls_stream.h>
#include <math.h>
#include <stdint.h>
#include <string.h>

using namespace std;

/// This is top function.
/// Latency=4150, interval=4150
/// DSP=0, BRAM=0
void prefix(
  ap_int<32> v0[8][128]
) {	// L2, [0,4150)
  #pragma HLS interface s_axilite port=return bundle=ctrl
  #pragma HLS resource variable=v0 core=ram_t2p_bram

  for (int v1 = 0; v1 < 8; v1 += 1) {	// L4, [0,1042), iterCycle=130, II=130
    for (int v2 = 0; v2 < 128; v2 += 1) {	// L5, [0,130), iterCycle=1, II=1
      ap_int<32> v3 = v1;	// L6, [0,0)
      ap_int<32> v4 = v2;	// L7, [0,0)
      ap_int<32> v5 = v3 * (ap_int<32>)100;	// L8, [0,0)
      ap_int<32> v6 = v5 + v4;	// L9, [0,0)
      v0[v1][v2] = v6;	// L10, [0,1)
    }
  }
  for (int v7 = 0; v7 < 8; v7 += 1) {	// L13, [1042,4148), iterCycle=388, II=388
    ap_int<32> v8 = v0[v7][0];	// L14, [0,2)
    for (int v9 = 0; v9 < 128; v9 += 1) {	// L15, [2,388), iterCycle=3, II=3
      ap_int<32> v10 = v0[v7][v9];	// L16, [0,2)
      ap_int<32> v11 = v10 + v8;	// L17, [2,2)
      v0[v7][v9] = v11;	// L18, [2,3)
    }
  }
}

