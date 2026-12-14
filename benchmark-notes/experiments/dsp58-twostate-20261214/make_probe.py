#!/usr/bin/env python3
"""Generate a narrow experimental two-state DSP58 probe from a locally installed Vivado model.

This is for simulator compatibility experiments only; do not use where Z can reach
an input. No vendor source is redistributed.
"""
import argparse
import re
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path, help="Vivado unisims/DSP58.v")
parser.add_argument("output", type=Path, help="output DSP58_probe.v")
args = parser.parse_args()
source = args.source.read_text()
if source.count("module DSP58 #(") != 1:
    raise SystemExit("unsupported DSP58 source format")
source = source.replace("module DSP58 #(", "module DSP58_probe #(", 1)
source, eq = re.subn(r"\b[A-Za-z_][A-Za-z_0-9]*(?:\[\d+\])?\s*===\s*1'bz", "1'b0", source)
source, ne = re.subn(r"\b[A-Za-z_][A-Za-z_0-9]*(?:\[\d+\])?\s*!==\s*1'bz", "1'b1", source)
if (eq, ne) != (143, 49):
    raise SystemExit(f"unexpected comparisons: {eq=}, {ne=}; review tool version")
args.output.write_text(source)
print(f"Generated {args.output}: {eq} equal and {ne} unequal Z comparisons replaced")
