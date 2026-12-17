#!/usr/bin/env python3
"""Add a selected FIFO flow snapshot to the existing pointer-probe driver."""
import argparse
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('source', type=Path)
p.add_argument('header', type=Path)
p.add_argument('output', type=Path)
a = p.parse_args()
s, hdr = a.source.read_text(), a.header.read_text()
lines, ids = [], []
for i in list(range(10)) + [11, 12, 15, 17]:
    base = f'lint_top__DOT__dut__DOT__resnet50_finn_i__DOT__StreamingFIFO_rtl_{i}__DOT__inst__DOT__fifo__DOT__'
    names = ['cnt_push', 'genSRL__DOT__bload', 'genSRL__DOT__Vld']
    if all(base + n in hdr for n in names):
        ids.append(i)
        args = ', '.join('(unsigned)dut.rootp->' + base + n for n in names)
        lines.append(f'   std::fprintf(stderr,"FIFO_FLOW id={i} push=%u bload=%u vld=%u\\n", {args});')
if ids != [1, 3, 5, 6, 7, 9, 12, 15, 17]:
    raise ValueError(f'unexpected generated simulator signal set: {ids}')
needle = '  if (cycles == 10000000ULL) {\n'
if s.count(needle) != 1 or a.output.exists():
    raise ValueError('source marker missing or output already exists')
a.output.write_text(s.replace(needle, needle + '\n'.join(lines) + '\n'))
print('instrumented FIFO IDs:', ids)
