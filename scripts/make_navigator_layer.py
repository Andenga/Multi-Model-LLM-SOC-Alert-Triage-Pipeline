import json
import sys

from eval.score import load

run_id = sys.argv[1]
df = load(run_id)
tp = df[df.label == 'true_positive']
per = tp.groupby('true_technique').agg(
    n=('alert_id', 'size'),
    recall=('decision', lambda s: (s == 'escalate').mean()),
)

layer = {
    'name': 'TriageForge Recall by Technique (Test Split)',
    'versions': {'attack': '17', 'navigator': '5.1.0', 'layer': '4.5'},
    'domain': 'enterprise-attack',
    'gradient': {'colors': ['#ff6666', '#ffe766', '#8ec843'], 'minValue': 0, 'maxValue': 1},
    'techniques': [
        {'techniqueID': t, 'score': float(r.recall), 'comment': f'n={int(r.n)}'}
        for t, r in per.iterrows()
    ],
}
json.dump(layer, open('docs/navigator_layer.json', 'w'), indent=2)
print(len(layer['techniques']), 'techniques written to docs/navigator_layer.json')
