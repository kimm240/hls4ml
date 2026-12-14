from pathlib import Path
import json,shlex
b=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=b/'realcal_xsim_verilator_memory_crosscheck_20261214'
d=json.loads((p/'result.json').read_text())
other=set(d['verilator_only_paths'])
project=b/'realcal_full_stitched_rtlsim_20261212/work/rtlsim_resnet50_finn_wrapper_24axje22/rtlsim.prj'
sources=[]
for line in project.read_text().splitlines():
 parts=shlex.split(line)
 if len(parts)>=3 and Path(parts[2]).is_file():sources.append(Path(parts[2]))
text_refs=set()
for f in sources:
 with f.open(errors='replace') as inp:
  for row in inp:
   if chr(34) in row:text_refs.update(x for x in row.split(chr(34))[1::2] if x.startswith('/'))
remaining=other-text_refs
prefixes={x.split('threshs_',1)[0] for x in remaining if 'threshs_' in x}
found={x for x in remaining if 'threshs_' in x and x.split('threshs_',1)[0] in text_refs}
out={'scope':'static textual prefix crosscheck only; actual instantiated loops and data loaded not observed','verilator_only':len(other),'direct_parameter_strings':len(other&text_refs),'assembled_threshold_names':len(found),'unique_threshold_prefixes':len(prefixes),'threshold_prefixes_in_xsim_sources':sum(x in text_refs for x in prefixes),'still_unresolved_count':len(remaining-found),'still_unresolved_sample':sorted(remaining-found)[:10]}
(p/'assembled_prefix_audit.json').write_text(json.dumps(out,indent=2)+chr(10))
print(json.dumps(out,indent=2))
