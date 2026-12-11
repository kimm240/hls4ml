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
