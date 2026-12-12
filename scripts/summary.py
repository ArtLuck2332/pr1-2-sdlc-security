import json
import pathlib
import sys
from collections import Counter

root = pathlib.Path('reports')
for phase in sys.argv[1:] or ('baseline', 'fixed'):
    print(f'=== {phase.upper()} ===')
    for name in ('bandit', 'zap'):
        p = root / f'{phase}-{name}.json'
        if not p.exists():
            print(f'{name}: report not available'); continue
        d = json.loads(p.read_text())
        if name == 'bandit':
            items = d['results']
            print(f'Bandit: {len(items)} findings; {dict(Counter(x["issue_severity"] for x in items))}; errors={len(d.get("errors", []))}')
            for x in items:
                print(x['test_id'], x['issue_severity'], x['issue_text'])
        else:
            alerts = [a for site in d['site'] for a in site.get('alerts', [])]
            print(f'ZAP: {len(alerts)} alert records; {dict(Counter(a.get("riskcode", "?") for a in alerts))}; riskcode 0=Info 1=Low 2=Medium 3=High')
            for a in alerts:
                print(a.get('pluginid'), a.get('riskdesc'), a.get('name', a.get('alert')), 'instances=', len(a.get('instances', [])))
