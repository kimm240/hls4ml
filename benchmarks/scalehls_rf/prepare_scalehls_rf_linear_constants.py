from pathlib import Path
p=Path('/home/user/ai-toolchain-benchmark-20261208/rf/scalehls_mark_constants.py')
s=p.read_text().replace('scalehls_integer8_full_probe_20261210','scalehls_integer8_linear_threshold_20261210').replace('scalehls_integer8_mark_constants_20261210','scalehls_integer8_linear_constants_20261210')
exec(compile(s,str(p),'exec'))
runner=p.parent/'scalehls_integer8_linear_constants_20261210/run_lower.py'
runner.write_text(runner.read_text().replace('scalehls_integer8_full_probe_20261210', 'scalehls_integer8_linear_constants_20261210'))
