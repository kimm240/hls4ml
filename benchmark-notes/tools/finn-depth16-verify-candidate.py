#!/usr/bin/env python3
"""Verify the 14-depth-change candidate against its recorded source manifest."""
import hashlib, json
from pathlib import Path
p = Path(__file__).resolve().parent
m = json.loads((p / 'manifest.json').read_text())
rows = m['rows']
expected = set(range(10)) | {11, 12, 15, 17}
assert len(rows) == len(expected) and {r['fifo'] for r in rows} == expected
base = p.parent / 'realcal_verilator5_build_probe_20261214' / 'sources.f'
original_list = base.read_text()
candidate_list = (p / 'sources.f').read_text()
for row in rows:
    source, candidate = Path(row['original']), Path(row['candidate'])
    a, b = source.read_bytes(), candidate.read_bytes()
    assert hashlib.sha256(a).hexdigest() == row['original_sha256']
    assert hashlib.sha256(b).hexdigest() == row['candidate_sha256']
    assert a.count(b'.DEPTH(2)') == 1
    assert b == a.replace(b'.DEPTH(2)', b'.DEPTH(16)', 1)
    assert original_list.count(str(source)) == 1
    original_list = original_list.replace(str(source), str(candidate), 1)
assert original_list == candidate_list
print('PASS: 14 wrapper hashes and exact depth substitutions; all other source-list entries unchanged')
