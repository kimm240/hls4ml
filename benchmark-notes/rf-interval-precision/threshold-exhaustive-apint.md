# Exhaustive signed 19-bit threshold input check

The [host C++ test](check_threshold_exhaustive_apint.cpp) calls the generated
`nnet_multithreshold.h` template using Vitis 2024.2 `ap_int<19>` inputs and
`ap_int<32>` thresholds and outputs. For each of 44 threshold channels
in the RF model it tested every signed 19-bit value (-262,144 through
262,143): 23,068,672 combinations total. Every output matched an independent
ascending cursor that counts thresholds less than or equal to the input.

On the shared host, the final test compiled in 1.01 s wall and ran in
0.12 s wall, as reported by `/usr/bin/time -p`. The exact local generated
header and threshold files are required; they are not included here.

The result covers this template and instantiation over the entire 19-bit
input domain for these constants. It does not validate other input widths,
HLS synthesis or RTL, the full model's intermediate values, or end-to-end
model equivalence. Some model threshold layers use other input widths.
