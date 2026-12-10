from pathlib import Path
import json, re, shutil, subprocess

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
src = root / 'hls4ml_serial_memory_experiment_20261210'
dst = root / 'hls4ml_serial_broadcast_compact_20261210'
dst.mkdir(exist_ok=False)
shutil.copytree(src / 'firmware', dst / 'firmware')
for name in ('build_prj.tcl', 'project.tcl', 'smallcloud_test.cpp', 'build_opt.tcl'):
    shutil.copy2(src / name, dst / name)
shutil.copytree(src / 'tb_data', dst / 'tb_data')
for artifact in (dst / 'tb_data').glob('*results*.log'):
    artifact.unlink()
cpp_path = dst / 'firmware/smallcloud.cpp'
param_path = dst / 'firmware/parameters.h'
cpp, params = cpp_path.read_text(), param_path.read_text()
records = []
for layer in range(202, 221, 2):
    for prefix in ('s', 'b'):
        name = f'{prefix}{layer}'
        txt = dst / f'firmware/weights/{name}.txt'
        header = dst / f'firmware/weights/{name}.h'
        values = [v.strip() for v in txt.read_text().replace('\n', ' ').split(',') if v.strip()]
        raw = header.read_text()
        dims = re.search(r'//Numpy array shape \[(\d+), (\d+), (\d+)\]', raw)
        assert dims, name
        channels, h, w = map(int, dims.groups())
        spatial = h * w
        assert len(values) == channels * spatial
        compressed = []
        for ch in range(channels):
            block = values[ch * spatial:(ch + 1) * spatial]
            assert all(v == block[0] for v in block), (name, ch)
            compressed.append(block[0])
        init = re.search(r'= \{([^}]*)\};', raw, re.S)
        assert init, name
        header_values = [v.strip() for v in init.group(1).split(',') if v.strip()]
        assert header_values == values, name
        raw = raw[:init.start(1)] + ', '.join(compressed) + raw[init.end(1):]
        raw = raw.replace(f'{name}[{len(values)}]', f'{name}[{channels}]')
        assert f'{name}[{len(values)}]' not in raw
        header.write_text(raw)
        txt.write_text(', '.join(compressed))
        old = f'nnet::load_weights_from_txt<model_default_t, {len(values)}>({name},'
        new = f'nnet::load_weights_from_txt<model_default_t, {channels}>({name},'
        assert cpp.count(old) == 1
        cpp = cpp.replace(old, new)
        records.append(dict(name=name, original=len(values), compressed=channels, spatial=spatial))
    pat = rf'(struct config{layer} : nnet::batchnorm_config \{{)(.*?)(\n\}};)'
    match = re.search(pat, params, re.S)
    assert match, layer
    body = match.group(2)
    old = 'static const unsigned n_scale_bias = (n_filt == -1) ? n_in : n_filt;'
    assert body.count(old) == 1
    body = body.replace(old, f'static const unsigned n_scale_bias = {channels};\n    static const unsigned spatial_size = {spatial};')
    params = params[:match.start(2)] + body + params[match.end(2):]
    old_call = f', config{layer}>('
    assert cpp.count(old_call) == 1
    cpp = cpp.replace(f'nnet::normalize<', f'nnet::normalize<', 1)
    pat_call = rf'nnet::normalize<([^\n]+), config{layer}>\('
    cpp, changed = re.subn(pat_call, rf'nnet::normalize_channel_first<\1, config{layer}>(', cpp)
    assert changed == 1, layer
cpp_path.write_text(cpp)
param_path.write_text(params)
header = dst / 'firmware/nnet_utils/nnet_batchnorm.h'
s = header.read_text()
anchor = '// ****************************************************\n//       Merged Batch Normalization and Quantized Tanh'
assert s.count(anchor) == 1
fn = '''template <class data_T, class res_T, typename CONFIG_T>
void normalize_channel_first(data_T data[CONFIG_T::n_in], res_T res[CONFIG_T::n_in],
                             typename CONFIG_T::scale_t scale[CONFIG_T::n_scale_bias],
                             typename CONFIG_T::bias_t bias[CONFIG_T::n_scale_bias]) {
    for (unsigned i = 0; i < CONFIG_T::n_in; ++i) {
        #pragma HLS PIPELINE II=1
        const unsigned channel = i / CONFIG_T::spatial_size;
        res[i] = CONFIG_T::template product<data_T, typename CONFIG_T::scale_t>::product(data[i], scale[channel]) + bias[channel];
    }
}

'''
header.write_text(s.replace(anchor, fn + anchor))
(dst / 'broadcast_compression.json').write_text(json.dumps(records, indent=2) + '\n')
launcher = dst / 'run_csim.sh'
shutil.copy2(src / 'run_csim.sh', launcher)
with (dst / 'launcher.log').open('w') as log:
    proc = subprocess.Popen([str(launcher)], cwd=dst, stdin=subprocess.DEVNULL, stdout=log,
                            stderr=subprocess.STDOUT, start_new_session=True)
    (dst / 'launcher.pid').write_text(str(proc.pid) + '\n')
print('Broadcast-compressed C simulation PID', proc.pid, 'original', sum(x['original'] for x in records),
      'compressed', sum(x['compressed'] for x in records))
