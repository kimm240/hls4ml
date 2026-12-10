from pathlib import Path
p=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
s=(p/'run_scalehls_rf_probe.py').read_text().replace('scalehls_integer8_full_probe_20261210','scalehls_integer8_fc_interchange_20261210')
needle="s='\\n'.join(l for l in s.splitlines() if '#pragma HLS' not in l)+'\\n'"
insert='''old="""    for (int o = 0; o < 11; ++o) {
        int32_t sum = fc_bias[o];
        for (int c = 0; c < 8; ++c) for (int p = 0; p < 128; ++p)
            sum += int32_t(r2[c][p]) * fc_weight[(c*128+p)*11+o];
        output[o] = sum;
    }"""
new="""    int32_t accum[11];
    for (int o = 0; o < 11; ++o) accum[o] = fc_bias[o];
    for (int c = 0; c < 8; ++c) for (int p = 0; p < 128; ++p)
        for (int o = 0; o < 11; ++o)
            accum[o] += int32_t(r2[c][p]) * fc_weight[(c*128+p)*11+o];
    for (int o = 0; o < 11; ++o) output[o] = accum[o];"""
if s.count(old)!=1: raise ValueError('FC source pattern does not match')
s=s.replace(old,new)
'''
assert needle in s;s=s.replace(needle,insert+needle)
(p/'run_scalehls_rf_fc_interchange.py').write_text(s)
