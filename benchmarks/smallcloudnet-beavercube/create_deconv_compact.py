from pathlib import Path
import json,re,shutil,os
root=Path(__file__).resolve().parent
check=json.loads((root/'compact_codegen_mapping_check.json').read_text())
assert check['total_mismatches']==0 and len(check['configs'])==13
src=root/'hls4ml_deconv_extension'
dst=root/'hls4ml_deconv_compact'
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
assert len(names)==13 and set(names)==set(check['configs']),names
new=pattern.sub(compact,s)
tmp=header.with_suffix('.h.tmp')
tmp.write_text(new)
os.replace(tmp,header)

import numpy as np
a=np.load(root/'synthetic_32_fixture.npz')
for key,name in [('input','tb_input_features.dat'),('output','tb_output_predictions.dat')]:
 (dst/'tb_data'/name).write_text(' '.join(format(float(x),'.9g') for x in a[key].reshape(-1))+'\n')
shutil.copy2('/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/hls4ml_safe_names/generated_compact/build_opt.tcl',dst/'build_opt.tcl')
print('created',dst,'compact classes',len(names))
