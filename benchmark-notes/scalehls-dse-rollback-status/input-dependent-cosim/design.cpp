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
/// Latency=3108, interval=3108
/// DSP=0, BRAM=0
void prefix(
  ap_int<32> v0[8][128]
) {	// L2, [0,3108)
  #pragma HLS interface s_axilite port=return bundle=ctrl
  #pragma HLS resource variable=v0 core=ram_t2p_bram

  for (int v1 = 0; v1 < 8; v1 += 1) {	// L3, [0,3106), iterCycle=388, II=388
    ap_int<32> v2 = v0[v1][0];	// L4, [0,2)
    for (int v3 = 0; v3 < 128; v3 += 1) {	// L5, [2,388), iterCycle=3, II=3
      ap_int<32> v4 = v0[v1][v3];	// L6, [0,2)
      ap_int<32> v5 = v4 + v2;	// L7, [2,2)
      v0[v1][v3] = v5;	// L8, [2,3)
    }
  }
}

