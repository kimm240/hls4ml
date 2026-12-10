#!/usr/bin/env python3
"""Check the HLS runner's little-endian four-int8 packing for RF fixtures."""
import argparse
from pathlib import Path
import struct

p=argparse.ArgumentParser()
p.add_argument('fixtures',type=Path)
a=p.parse_args()
data=list(map(int,a.fixtures.read_text().split()))
if len(data)%267: raise SystemExit('incomplete fixture record')
inputs=[v for k in range(len(data)//267) for v in data[k*267:k*267+256]]
if not all(-128<=v<=127 for v in inputs): raise SystemExit('input out of int8 range')
words=[sum((v&255)<<(8*j) for j,v in enumerate(inputs[k:k+4])) for k in range(0,len(inputs),4)]
recovered=list(struct.unpack(f'<{len(inputs)}b',struct.pack(f'<{len(words)}I',*words)))
if recovered!=inputs: raise SystemExit('pack/unpack mismatch')
print(f'PACK_PASS {len(inputs)} int8 values roundtrip')
