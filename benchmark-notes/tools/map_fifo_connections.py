#!/usr/bin/env python3
"""Extract generated stitched-Verilog FIFO data-net endpoints; no handshake inference."""
import argparse
import hashlib
import json
import re
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('verilog', type=Path)
p.add_argument('previous_map', type=Path, help='observed FIFO IDs and prior mapping')
p.add_argument('output', type=Path)
a = p.parse_args()
data = a.verilog.read_bytes()
s = data.decode()
old = json.loads(a.previous_map.read_text())
# Vivado-generated instances use one named-port connection per line.
instances = {}
for m in re.finditer(r'(?m)^\s*(\w+)\s+(\w+)\s*\n\s*\((.*?)\);', s, re.S):
    typ, name, body = m.groups()
    ports = dict(re.findall(r'\.(\w+)\s*\(\s*(\w+)\s*\)', body))
    if ports:
        instances[name] = (typ, ports)
rows = []
for prev in old['rows']:
    fid = prev['fifo']
    name = f'StreamingFIFO_rtl_{fid}'
    typ, ports = instances[name]
    incoming = ports['in0_V_TDATA']
    outgoing = ports['out0_V_TDATA']
    if (incoming, outgoing) != (prev['input_data_net'], prev['output_data_net']):
        raise ValueError(f'previous mapping mismatch for {name}')
    endpoints = []
    for other, (other_type, other_ports) in instances.items():
        if other == name:
            continue
        for port, net in other_ports.items():
            if net == outgoing:
                endpoints.append({'instance': other, 'type': other_type, 'port': port})
    rows.append({'fifo': fid, 'type': typ, 'input_data_net': incoming,
                 'output_data_net': outgoing, 'output_net_endpoints': endpoints})
result = {'source': str(a.verilog), 'source_sha256': hashlib.sha256(data).hexdigest(),
          'selection': 'FIFO IDs from previous_map; original sample at cycle 10000000',
          'caveat': 'Data-net endpoint names do not establish direction, handshake state, or root cause.',
          'rows': rows}
a.output.write_text(json.dumps(result, indent=2) + '\n')
print(f'verified {len(rows)} FIFO mappings; wrote {a.output}')
