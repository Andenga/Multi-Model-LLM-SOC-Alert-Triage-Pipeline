import json

import pandas as pd

df = pd.read_pickle('data/alerts/labels_draft.pkl')
parts = [g.sample(min(len(g), 20), random_state=1) for _, g in df.groupby('origin')]
sample = pd.concat(parts + [df[df.label == 'needs_review']]).drop_duplicates('alert_id')
changes = 0
for idx, r in sample.iterrows():
    print('=' * 70)
    print(r.alert_id, r.origin, '|', r.rule_title, '(' + str(r.rule_level) + ')')
    print(json.dumps(r.fields, indent=2)[:1500])
    print('current label:', r.label)
    ans = input('[t]rue_pos  [f]alse_pos  [a]mbiguous  [enter]=keep > ').strip().lower()
    new = {'t': 'true_positive', 'f': 'false_positive', 'a': 'ambiguous'}.get(ans)
    df.loc[idx, 'reviewed'] = True
    if new and new != r.label:
        df.loc[idx, ['label', 'label_source']] = [new, 'manual']
        changes += 1
print('changed', changes, 'of', len(sample))
df.to_pickle('data/alerts/labels_draft.pkl')
