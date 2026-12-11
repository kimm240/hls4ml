# Generated threshold header: C++ boundary test

`check_threshold_cpp.cpp` includes the generated
`nnet_multithreshold.h` and calls its actual template using the nine
threshold files. It checks 44 distinct threshold channels and 32,732
boundary representatives against a linear count of values less than or equal
to the input. All checks passed. These include each threshold and adjacent
integers and signed 32-bit extrema; generated threshold arrays were sorted.

The test used host g++ with int64 input and int32 output, not the HLS
project's ap_int data types or an RTL simulation. It verifies the generated
algorithm with real constants for these representatives, not HLS cast
semantics or all possible C++ template instantiations. The local generated
project and weights are required.

On the shared host, g++ -O2 -std=c++17 -Wall -Wextra -Werror took
0.57 s wall; the test was below the 0.01 s resolution of `time -p`.

A second test, [check_threshold_apint.cpp](check_threshold_apint.cpp),
instantiated the same generated template with Vitis 2024.2 `ap_int<19>`
input and `ap_int<32>` thresholds and output. It covered 32,732 boundary
cases across 44 channels, including the signed 19-bit endpoints, and all
matched the independent linear count. The shared-host compile wall time was
1.10 s and execution was below the 0.01 s timer resolution. These host C++
checks exercise the AP types, but they do not prove RTL behavior, cover
full model intermediate states, or run every type used by every layer.
