from pathlib import Path
import shutil,json
root=Path(__file__).resolve().parent
src=root/'generated_compact'
dst=root/'generated_compact_fixed24'
assert not dst.exists(),f'refuse to overwrite {dst}'
def ignore(path,names):
 return [n for n in names if n.endswith('_prj') or n in ('vivado.log','vivado.jou','vitis_hls.log')]
shutil.copytree(src,dst,symlinks=True,ignore=ignore)
p=dst/'firmware/defines.h'
s=p.read_text();count=s.count('ap_fixed<16,6>')
assert count>0
p.write_text(s.replace('ap_fixed<16,6>','ap_fixed<24,12>'))
for name in ('tb_input_features.dat','tb_output_predictions.dat'):
 p=dst/'tb_data'/name
 with p.open() as f:line=f.readline()
 assert line
 p.write_text(line)
manifest={'scope':'diagnostic full-model C simulation; first image only; changed generated default ap_fixed<16,6> types to ap_fixed<24,12>; other inferred precisions unchanged',
          'replaced_type_occurrences':count,'source':'generated_compact','runtime_numerical_equivalence_unverified':True}
(root/'compact_fixed24_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2))
