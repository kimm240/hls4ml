#include <cstdint>
#include <cstring>
#include "floating_point_v7_1_bitacc_cmodel.h"
extern "C" uint32_t fp_add(uint32_t a,uint32_t b) { float x,y,z; std::memcpy(&x,&a,4);std::memcpy(&y,&b,4);xip_fpo_add_flt(&z,x,y);uint32_t r;std::memcpy(&r,&z,4);return r; }
extern "C" uint32_t fp_mul(uint32_t a,uint32_t b) { float x,y,z; std::memcpy(&x,&a,4);std::memcpy(&y,&b,4);xip_fpo_mul_flt(&z,x,y);uint32_t r;std::memcpy(&r,&z,4);return r; }
extern "C" uint32_t fp_sitofp(uint32_t a) { float z; xip_fpo_fixtoflt_flt_int(&z,static_cast<int32_t>(a));uint32_t r;std::memcpy(&r,&z,4);return r; }
