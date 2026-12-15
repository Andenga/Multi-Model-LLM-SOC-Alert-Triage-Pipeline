import sys

from eval.score import load, mcnemar, score

a, b = load(sys.argv[1]), load(sys.argv[2])
for name, d in (('A', a), ('B', b)):
    s = score(d)
    print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})
m = a.merge(b, on='alert_id', suffixes=('_a', '_b'))
print('verdict flips:', int((m.verdict_a != m.verdict_b).sum()), '| decision flips:', int((m.decision_a != m.decision_b).sum()), 'of', len(m))
print('attacks deprioritized by B but not A:', int(((m.label_a == 'true_positive') & (m.decision_a == 'escalate') & (m.decision_b == 'deprioritize')).sum()))
print('false escalations fixed by B:', int(((m.label_a == 'false_positive') & (m.decision_a == 'escalate') & (m.decision_b == 'deprioritize')).sum()))
print('McNemar (A-only-right, B-only-right, p):', mcnemar(a, b))
m[m.decision_a != m.decision_b][['alert_id', 'label_a', 'verdict_a', 'verdict_b', 'decision_a', 'decision_b']].to_csv('eval/results/flips.csv', index=False)