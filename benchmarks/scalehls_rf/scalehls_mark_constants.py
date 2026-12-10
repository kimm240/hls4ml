from pathlib import Path
import re,json
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
src=root/'scalehls_integer8_full_probe_20261210'
dst=root/'scalehls_integer8_mark_constants_20261210'
dst.mkdir(exist_ok=False)
text=(src/'frontend.mlir').read_text()
lines=text.splitlines()
n=0
for i,line in enumerate(lines):
    if re.match(r'\s*memref\.global "private" @',line):
        if '= dense<' not in line: raise ValueError('non-dense global')
        lines[i]=line.replace('memref.global "private" @','memref.global "private" constant @',1)
        n+=1
if n != 16: raise ValueError(f'expected 16 constants, got {n}')
(dst/'frontend.mlir').write_text('\n'.join(lines)+'\n')
(dst/'mark_constants.json').write_text(json.dumps(dict(globals_marked=n,scope='C++ source declares all sixteen global weight arrays static const; MLIR rewrite not independently validated'),indent=2)+'\n')
p=(root/'run_scalehls_rf_lower.py').read_text().replace('scalehls_integer8_full_probe_20261210','scalehls_integer8_mark_constants_20261210')
(dst/'run_lower.py').write_text(p)
