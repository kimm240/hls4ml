#!/usr/bin/env python3
"""Numerical hypothesis for an Allo index-type investigation, not an Allo test."""
import struct


def fp16(value):
    return struct.unpack("e", struct.pack("e", value))[0]


def main():
    # 1x1 convolution, width 2051, stride 1, no padding.
    # Emulates conversion of the coordinate to half precision before indexing.
    signal = [0.0] * 2051
    signal[2048], signal[2049] = 1.0, 2.0
    position = 2049
    converted_index = int(fp16(position))
    expected = signal[position]
    emulated = signal[converted_index]
    print(f"coordinate={position} fp16_index={converted_index}")
    print(f"integer_index_result={expected} emulated_fp16_index_result={emulated}")
    assert expected != emulated, "the hypothesis case did not reproduce"


if __name__ == "__main__":
    main()
