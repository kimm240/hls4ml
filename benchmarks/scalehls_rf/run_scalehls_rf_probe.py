from pathlib import Path
import subprocess,json,time,ctypes
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208')
src=root/'rf/direct_integer8_static_bounds_20261210'
out=root/'rf/scalehls_integer8_full_probe_20261210'
out.mkdir(exist_ok=False)
(out/'weights.h').write_text((src/'weights.h').read_text())
s=(src/'rf_integer8.cpp').read_text().replace('#include "rf_integer8.hpp"','#include <cstdint>')
s='\n'.join(l for l in s.splitlines() if '#pragma HLS' not in l)+'\n'
s=s.replace('void rf_integer8(const ap_int<8> input[256], ap_int<32> output[11])','extern "C" void rf_integer8(const int8_t input[256], int32_t output[11])').replace('input[c*128+p].to_int()','input[c*128+p]')
(out/'rf_integer8.cpp').write_text(s)
r={'status':'running','scope':'same RF integer full graph; C++ adaptation and ScaleHLS frontend probe, not RTL'}
(out/'result.json').write_text(json.dumps(r,indent=2))
try:
    with (out/'native_build.log').open('w') as f:
        subprocess.run(['g++','-O2','-shared','-fPIC','-o',str(out/'native.so'),str(out/'rf_integer8.cpp')],check=True,stdout=f,stderr=subprocess.STDOUT)
    lib=ctypes.CDLL(str(out/'native.so')); fn=lib.rf_integer8
    fn.argtypes=[ctypes.POINTER(ctypes.c_int8),ctypes.POINTER(ctypes.c_int32)]
    inputs=np.loadtxt(src/'native_220_inputs.txt',dtype=np.int8).reshape(220,256)
    expected=np.loadtxt(src/'native_220_outputs.txt',dtype=np.int32).reshape(220,11)
    actual=np.empty((220,11),dtype=np.int32)
    for i in range(220): fn(inputs[i].ctypes.data_as(ctypes.POINTER(ctypes.c_int8)),actual[i].ctypes.data_as(ctypes.POINTER(ctypes.c_int32)))
    r.update(native_matched=int(np.count_nonzero(actual==expected)),native_values=int(actual.size))
    if not np.array_equal(actual,expected): raise RuntimeError('native adaptation mismatch')
    cmd=[str(root/'engines/scalehls/polygeist/build-benchmark/bin/cgeist'),str(out/'rf_integer8.cpp'),'-function=rf_integer8','-S','-memref-fullrank','-raise-scf-to-affine']
    t=time.monotonic()
    with (out/'frontend.mlir').open('w') as mlir,(out/'frontend.log').open('w') as log:
        p=subprocess.run(cmd,cwd=out,stdout=mlir,stderr=log)
    r.update(status='frontend_completed' if p.returncode==0 else 'frontend_failed',frontend_exit_code=p.returncode,frontend_wall_seconds=time.monotonic()-t)
except Exception as e:r.update(status='failed',error=repr(e))
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
