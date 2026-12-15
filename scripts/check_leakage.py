from pathlib import Path

import pandas as pd

lab = pd.read_csv('data/labels.csv')
al = pd.read_json('data/alerts/all_alerts.jsonl', lines=True)[['alert_id', 'source_file']]
m = lab.merge(al, on='alert_id')
m['file'] = m.source_file.map(lambda p: Path(p).name)
dev, test = m[m.split == 'dev'], m[m.split == 'test']
print('shared alert ids:', len(set(dev.alert_id) & set(test.alert_id)))
print('shared groups   :', len(set(dev.group) & set(test.group)))
print('shared files    :', sorted(set(dev.file) & set(test.file))[:10])
print('test has both classes:', set(test.label) == {'true_positive', 'false_positive'})
