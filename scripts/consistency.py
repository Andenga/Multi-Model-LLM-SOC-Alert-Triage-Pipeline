import glob
import json
import sys

import pandas as pd

tag = sys.argv[1]
lab = pd.read_csv('data/labels.csv')[['alert_id', 'label']]
groups = {}
for p in glob.glob('eval/results/runs/*/config.json'):
    c = json.load(open(p, encoding='utf-8'))
    if c.get('tag') == tag:
        groups.setdefault((c['model'], c['settings'].get('temperature')), []).append(c['run_id'])
out = []
for (model, temp), ids in sorted(groups.items(), key=lambda x: (x[0][0], str(x[0][1]))):
    d = pd.concat([pd.read_csv('eval/results/runs/' + i + '/results.csv').assign(rep=k) for k, i in enumerate(ids)])
    same = lambda col: float((d.pivot(index='alert_id', columns='rep', values=col).nunique(axis=1) == 1).mean())
    m = d.merge(lab, on='alert_id')
    flips = m[(m.label == 'true_positive') & (m.verdict == 'likely_benign')].alert_id.nunique()
    out.append({
        'model': model, 'temperature': temp, 'repeats': len(ids),
        'identical_verdict': round(same('verdict'), 3), 'identical_decision': round(same('decision'), 3),
        'parse_fail': round(d.parse_failed.mean(), 3), 'evidence_ok': round(d.evidence_valid.mean(), 3),
        'confidence_sd': round(d.groupby('alert_id').confidence.std().mean(), 3),
        'attacks_called_benign_in_any_repeat': int(flips),
    })
res = pd.DataFrame(out)
res.to_csv('eval/model_bench/consistency_' + tag + '.csv', index=False)
print(res.to_string(index=False))
