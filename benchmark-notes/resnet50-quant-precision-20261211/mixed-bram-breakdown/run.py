from pathlib import Path
import datetime, hashlib, json

root = Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
out = root / 'mixedpc_bram_breakdown_20261211'
out.mkdir(exist_ok=True)
result = {
    'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'scope': 'FINN per-layer analytical BRAM18 grouped by operator family',
    'limitations': [
        'not synthesized or physically measured utilization',
        'grouped by FINN node name prefix',
        'memory modes and folding may change estimated resources',
        'target xczu7ev has 624 BRAM18',
    ],
    'variants': {},
}
for bits in (4, 6):
    path = root / f'quant{bits}mixedpc_auto_estimate_20261211/build/report/estimate_layer_resources.json'
    raw = path.read_bytes()
    report = json.loads(raw)
    groups = {}
    for name, row in report.items():
        if name == 'total':
            continue
        kind = name.split('_')[0]
        group = groups.setdefault(kind, {'nodes': 0, 'BRAM18': 0.0, 'LUT': 0.0})
        group['nodes'] += 1
        group['BRAM18'] += row.get('BRAM_18K', 0)
        group['LUT'] += row.get('LUT', 0)
    assert sum(row['BRAM18'] for row in groups.values()) == report['total']['BRAM_18K']
    result['variants'][f'w{bits}'] = {
        'groups': groups,
        'total': report['total'],
        'source_report_sha256': hashlib.sha256(raw).hexdigest(),
    }
(out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
