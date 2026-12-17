#!/usr/bin/env python3
"""Check visible generated readmem calls against baseline; not a proof of all weights."""
from pathlib import Path
from collections import Counter
import hashlib, json, sys
p = Path(__file__).resolve().parent
base = json.loads((p.parent / 'realcal_verilator_memory_manifest2_20261214/manifest.json').read_text())
if base['state'] != 'passed' or not base['unique_paths']:
    raise SystemExit('invalid baseline')
expected = {x['path']: (x['references'], x['sha256']) for x in base['files']}
found = Counter()
unknown = []
for src in (p / 'obj_dir').glob('*.cpp'):
    for line in src.open(errors='replace'):
        if 'VL_READMEM_N(' not in line:
            continue
        count = line.count('VL_READMEM_N(')
        pieces = line.split(chr(34))
        if len(pieces) < 3 or count != 1:
            unknown.append(str(src))
        else:
            found[pieces[1]] += 1
bad = []
if set(found) != set(expected):
    bad.append('readmem path set differs')
for path, (references, digest) in expected.items():
    f = Path(path)
    if found[path] != references or not f.is_absolute() or not f.is_file():
        bad.append(path + ': references or file')
    elif hashlib.sha256(f.read_bytes()).hexdigest() != digest:
        bad.append(path + ': sha256')
print(json.dumps({'scope':'visible VL_READMEM_N paths only', 'baseline_paths':len(expected), 'candidate_paths':len(found), 'unknown':unknown, 'bad':bad}, indent=2))
sys.exit(bool(bad or unknown))
