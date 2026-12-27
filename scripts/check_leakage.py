import argparse
import sys
from pathlib import Path

import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument('--allow-source-overlap', action='store_true')
args = parser.parse_args()

lab = pd.read_csv('data/labels.csv')
al = pd.read_json('data/alerts/all_alerts.jsonl', lines=True)[['alert_id', 'source_file']]
m = lab.merge(al, on='alert_id')
m['file'] = m.source_file.map(lambda p: Path(p).name)
dev, test = m[m.split == 'dev'], m[m.split == 'test']

shared_ids = set(dev.alert_id) & set(test.alert_id)
shared_groups = set(dev.group) & set(test.group)
shared_files = set(dev.file) & set(test.file)

print('shared alert ids:', len(shared_ids))
print('shared groups   :', len(shared_groups))
print('shared files    :', sorted(shared_files))
print('test has both classes:', set(test.label) == {'true_positive', 'false_positive'})

failures = []
if shared_ids:
    failures.append('shared alert IDs')
if shared_groups:
    failures.append('shared groups')
if shared_files and not args.allow_source_overlap:
    failures.append('shared source files')

if failures:
    print('LEAKAGE FAIL:', '; '.join(failures), file=sys.stderr)
    raise SystemExit(1)

print('LEAKAGE OK')
