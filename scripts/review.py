import sys

from eval.score import load

d = load(sys.argv[1])
wrong = d[(d.label == 'false_positive') & (d.decision == 'escalate')]
print(wrong.verdict.value_counts(), '\n')
for r in wrong.head(10).itertuples():
    print(r.alert_id, r.rule_level, r.verdict, '|', r.reasoning)
    print('   missing:', r.missing_information, '| problems:', r.problems)