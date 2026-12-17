#!/usr/bin/env python3
"""Recreate the recorded wrapper-only depth candidate in a new directory."""
import argparse, hashlib, json, shutil
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
p = argparse.ArgumentParser()
p.add_argument('manifest', type=Path)
p.add_argument('base_build', type=Path)
p.add_argument('destination', type=Path)
a = p.parse_args()
manifest = json.loads(a.manifest.read_text())
rows = manifest['rows']
ids = set(range(10)) | {11, 12, 15, 17}
if len(rows) != len(ids) or {x['fifo'] for x in rows} != ids:
    raise SystemExit('unexpected FIFO set')
base = a.base_build.resolve()
dest = a.destination.resolve()
if dest.exists(): raise SystemExit('destination already exists')
source_list = (base / 'sources.f').read_text()
prepared = []
for r in rows:
    old = Path(r['original'])
    data = old.read_bytes()
    if sha(data) != r['original_sha256'] or data.count(b'.DEPTH(2)') != 1:
        raise SystemExit(f'original mismatch: {old}')
    changed = data.replace(b'.DEPTH(2)', b'.DEPTH(16)', 1)
    if sha(changed) != r['candidate_sha256'] or source_list.count(str(old)) != 1:
        raise SystemExit(f'candidate or source list mismatch: {old}')
    target = dest / 'wrappers' / f"StreamingFIFO_rtl_{r['fifo']}.v"
    source_list = source_list.replace(str(old), str(target), 1)
    prepared.append((r, target, changed))
# All originals are verified before creating a destination.
dest.mkdir(parents=True)
(dest / 'wrappers').mkdir()
for r, target, data in prepared:
    target.write_bytes(data)
    r['candidate'] = str(target)
for name in ('float_surrogate.sv', 'lint_top.sv', 'smoke.cpp', 'cmodel.cpp'):
    shutil.copy2(base / name, dest / name)
(dest / 'local_unisims').symlink_to(base / 'local_unisims', target_is_directory=True)
(dest / 'sources.f').write_text(source_list)
(dest / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(f'Created {dest}; copied support files from {base}. Build launcher must be adapted separately.')
