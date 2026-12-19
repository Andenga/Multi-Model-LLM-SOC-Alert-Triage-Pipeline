import sys

from eval.ensemble import evaluate, merged, strategies

runs = dict(a.split('=') for a in sys.argv[1:])
m = merged(runs)
res, disagree = strategies(m, list(runs))
table = evaluate(m, res)
print(table.to_string(index=False))
print('model disagreement rate (benign vs not):', round(disagree, 3))
table.to_csv('eval/model_bench/ensemble_results.csv', index=False)
