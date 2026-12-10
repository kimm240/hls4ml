from pathlib import Path
import json,re,shutil,os
root=Path(__file__).resolve().parent
check=json.loads((root/'compact_codegen_mapping_check.json').read_text())
assert check['total_mismatches']==0 and len(check['configs'])==20
src=root/'generated'
dst=root/'generated_compact'
assert not dst.exists(), f'refuse to overwrite {dst}'
shutil.copytree(src,dst,symlinks=True)
header=dst/'firmware/nnet_utils/nnet_code_gen.h'
s=header.read_text()
pattern=re.compile(r'template<class data_T, typename CONFIG_T>\nclass fill_buffer_(\d+)\s*:[\s\S]*?\n\};')
def compact(m):
 n=m.group(1)
 return f"""template<class data_T, typename CONFIG_T>
class fill_buffer_{n} : public nnet::FillConv2DBuffer<data_T, CONFIG_T> {{
  public:
    static void fill_buffer(
        data_T data[CONFIG_T::in_height * CONFIG_T::in_width * CONFIG_T::n_chan],
        data_T buffer[CONFIG_T::n_pixels][CONFIG_T::filt_height * CONFIG_T::filt_width * CONFIG_T::n_chan],
        const unsigned partition
    ) {{
        const int oh = partition / CONFIG_T::out_width;
        const int ow = partition % CONFIG_T::out_width;
        for (int kh = 0; kh < CONFIG_T::filt_height; ++kh)
            for (int kw = 0; kw < CONFIG_T::filt_width; ++kw)
                for (int ch = 0; ch < CONFIG_T::n_chan; ++ch) {{
                    const int ih = oh * CONFIG_T::stride_height + kh - CONFIG_T::pad_top;
                    const int iw = ow * CONFIG_T::stride_width + kw - CONFIG_T::pad_left;
                    const int bi = (kh * CONFIG_T::filt_width + kw) * CONFIG_T::n_chan + ch;
                    if (ih >= 0 && ih < CONFIG_T::in_height && iw >= 0 && iw < CONFIG_T::in_width)
                        buffer[0][bi] = data[(ih * CONFIG_T::in_width + iw) * CONFIG_T::n_chan + ch];
                    else
                        buffer[0][bi] = 0;
                }}
    }}
}};"""
names=[m.group(1) for m in pattern.finditer(s)]
assert len(names)==20 and set(names)==set(check['configs']),names
new=pattern.sub(compact,s)
tmp=header.with_suffix('.h.tmp')
tmp.write_text(new)
os.replace(tmp,header)
baseline=root.parent/'hls4ml/csim_unlimited_stack/tb_data'
for f in ('tb_input_features.dat','tb_output_predictions.dat'):
 shutil.copy2(baseline/f,dst/'tb_data'/f)
shutil.copy2(root.parent/'hls4ml/generated/build_opt.tcl',dst/'build_opt.tcl')
out={'scope':'diagnostic-only generated project copy; convolution buffer index mapping statically validated, full numerical equivalence unverified',
     'classes':names,'original_header_bytes':len(s.encode()),'compact_header_bytes':len(new.encode())}
(root/'compact_project_manifest.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
