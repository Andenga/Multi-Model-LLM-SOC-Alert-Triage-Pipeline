import json
from pathlib import Path

import pandas as pd

from triageforge.context import ALLOWED, normalize
from triageforge.guard import sanitize

Path('data/samples').mkdir(parents=True, exist_ok=True)
al = pd.read_json('data/alerts/all_alerts.jsonl', lines=True)
lab = pd.read_csv('data/labels.csv')[['alert_id', 'label']]
df = al.merge(lab, on='alert_id')
picked = pd.concat([g.sample(min(len(g), 10), random_state=1) for _, g in df.groupby('label')])
with open('data/samples/sample_alerts.jsonl', 'w', encoding='utf-8') as f:
    for r in picked.itertuples():
        fields = {k: sanitize(normalize(str(v), r.host), 400) for k, v in r.fields.items() if k in ALLOWED}
        d = {
            'alert_id': r.alert_id, 'timestamp': '2026-01-01T00:00:00Z', 'host': 'WS01',
            'rule_id': r.rule_id, 'rule_title': r.rule_title, 'rule_level': r.rule_level,
            'rule_tags': list(r.rule_tags), 'fields': fields, 'source_file': 'sample', 'origin': 'sample',
        }
        f.write(json.dumps(d) + '\n')
print(len(picked), 'sample alerts written')
