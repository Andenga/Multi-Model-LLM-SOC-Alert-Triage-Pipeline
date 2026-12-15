from pathlib import Path

import pandas as pd

from triageforge.enrich import technique_ids_from_tags

df = pd.read_json('data/alerts/all_alerts.jsonl', lines=True)
df['file'] = df['source_file'].map(lambda p: Path(p).name)
df['profile'] = df['file'].map(lambda f: f.split('__')[0] if '__' in f else 'public')
df['ts'] = pd.to_datetime(df['timestamp'], utc=True, errors='coerce')
tmap = pd.read_csv('data/attack_file_map.csv').set_index('source_file')['true_technique']

runs = pd.read_csv('data/atomic_runs.csv')
for c in ('start_utc', 'end_utc', 'cleanup_start_utc', 'cleanup_end_utc'):
    runs[c] = pd.to_datetime(runs[c], utc=True, errors='coerce')
PAD = pd.Timedelta(seconds=5)

def related(alert_tech, run_tech):
    return run_tech.startswith(alert_tech) or alert_tech.startswith(run_tech)

def hour_group(prefix, ts):
    return prefix + '_' + (ts.strftime('%Y%m%d_%H') if pd.notna(ts) else 'unknown')

def label_atomic(row):
    mine = runs[runs.profile == row.profile]
    for _, r in mine.iterrows():
        if r.cleanup_start_utc <= row.ts <= r.cleanup_end_utc:
            return 'ambiguous', None, 'atomic_cleanup', 'atomic_cleanup'
    for _, r in mine.iterrows():
        if r.start_utc - PAD <= row.ts <= r.end_utc + PAD:
            group = 'atomic_' + row.profile + '_' + str(r.technique_id) + '_t' + str(r.test_number)
            ids = technique_ids_from_tags(row.rule_tags)
            if any(related(i, r.technique_id) for i in ids):
                return 'true_positive', r.technique_id, 'atomic_window', group
            return 'needs_review', r.technique_id, 'atomic_window_unrelated', group
    return 'false_positive', None, 'atomic_outside_window', hour_group('atomic_outside_' + row.profile, row.ts)

labels, techs, sources, groups = [], [], [], []
for _, row in df.iterrows():
    if row.origin == 'lab_atomic':
        l, t, s, g = label_atomic(row)
    elif str(row.origin).startswith('public_attack'):
        l, t, s, g = 'true_positive', tmap.get(row.file), 'dataset_origin', row.file
    else:
        l, t, s, g = 'false_positive', None, 'dataset_origin', hour_group('benign_' + row.profile, row.ts)
    labels.append(l); techs.append(t); sources.append(s); groups.append(g)

df['label'], df['true_technique'], df['label_source'], df['group'] = labels, techs, sources, groups
df['reviewed'] = False
df['notes'] = ''
df.to_pickle('data/alerts/labels_draft.pkl')
print(df.label.value_counts(dropna=False))
print(df.origin.value_counts())
