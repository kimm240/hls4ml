from pathlib import Path
import re,json,hashlib,difflib
p=Path('/home/user/ai-toolchain-benchmark-20261208/rf/scalehls_dse_rollback_validation_20261211')
def normalize(s):
 s=re.sub(r' attributes \{[^}]*\}', '',s)
 s=re.sub(r' \{(?:timing|partition_indices|loop_info|parallel)[^}]*\}', '',s)
 return '\n'.join(line.strip() for line in s.splitlines())+'\n'
a=(p/'mixed_pre_dse.mlir').read_text();b=(p/'mixed_dse.mlir').read_text()
na=normalize(a);nb=normalize(b)
(p/'mixed_pre_normalized.mlir').write_text(na);(p/'mixed_post_normalized.mlir').write_text(nb)
diff=''.join(difflib.unified_diff(na.splitlines(True),nb.splitlines(True),fromfile='pre-dse',tofile='post-dse'))
(p/'mixed_normalized.diff').write_text(diff)
d={'scope':'Compare one mixed-loop IR before DSE and after pipeline, removing function attributes and known timing/partition/parallel annotations','matches_after_annotation_removal':na==nb,'pre_sha256':hashlib.sha256(a.encode()).hexdigest(),'post_sha256':hashlib.sha256(b.encode()).hexdigest(),'limitations':['syntactic comparison for one example, not general proof','removed attributes can affect hardware implementation and are not compared','pre-DSE includes frontend preprocessing and materialization','does not prove prior candidate bands were actually modified before guard rejected']}
(p/'mixed_structure_result.json').write_text(json.dumps(d,indent=2)+'\n')
