from pathlib import Path
p=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
s=(p/'run_scalehls_rf_probe.py').read_text()
s=s.replace("scalehls_integer8_full_probe_20261210", "scalehls_integer8_linear_threshold_20261210")
needle="s='\\n'.join(l for l in s.splitlines() if '#pragma HLS' not in l)+'\\n'"
insert='''start=s.index('static int16_t threshold(')
end=s.index('template <int CHANNELS>',start)
s=s[:start]+"static int16_t threshold(int32_t x, const int32_t* t, int offset) { int count=0; for (int i=0;i<255;++i) if (x>=t[i]) ++count; return int16_t(count+offset); }\\n"+s[end:]
'''
s=s.replace(needle,insert+needle)
(p/'run_scalehls_rf_linear_probe.py').write_text(s)
