import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from eval.score import (
    baseline,
    escalate_everything,
    grouped_bootstrap_ci,
    load,
    precision_at,
    score,
)

test_run_id = sys.argv[1]

systems = {
    'Escalate everything': escalate_everything(),
    'Baseline (Sigma medium+)': baseline(),
    'Full / gemma4:e4b (Winner)': load(test_run_id),
}

rows = {}
for name, d in systems.items():
    s = score(d)
    s['recall_ci'] = grouped_bootstrap_ci(d, 'recall') if 'group' in d.columns else None
    s['precision_at_1pct'] = precision_at(0.01, s['recall'], s['fpr']) if s['fpr'] == s['fpr'] else float('nan')
    if 'parse_failed' in d.columns:
        s['parse_fail'] = round(d.parse_failed.mean(), 3)
        s['evidence_fail'] = round(1 - d.evidence_valid.mean(), 3)
        s['p50_s'] = round(d.wall_seconds.median(), 2)
        s['p95_s'] = round(d.wall_seconds.quantile(0.95), 2)
    rows[name] = s

table = pd.DataFrame(rows).T
table.to_markdown('eval/results.md')
print('=== TEST COMPARISON TABLE ===')
print(table.to_string())

# Charts (Step 11.5)
metrics = ['precision', 'recall', 'queue_reduction']
x = np.arange(len(metrics))
w = 0.8 / len(table)
fig, ax = plt.subplots(figsize=(10, 5))
for i, (name, row) in enumerate(table.iterrows()):
    ax.bar(x + i * w, [row[m] for m in metrics], w, label=name)
ax.set_xticks(x + w * (len(table) - 1) / 2)
ax.set_xticklabels(metrics)
ax.set_ylim(0, 1.05)
ax.legend(fontsize=8)
ax.set_title(f'Test split results (n = {int(table.n.iloc[0])} alerts)')
fig.savefig('eval/results/comparison.png', dpi=200, bbox_inches='tight')

fig, ax = plt.subplots(figsize=(7, 5))
for name, row in table.iterrows():
    if 'p50_s' in row and row['p50_s'] == row['p50_s']:
        ax.scatter(row['p50_s'], row['recall'])
        ax.annotate(f"{name} (missed {int(row['missed_attacks'])})", (row['p50_s'], row['recall']), fontsize=8)
ax.set_xlabel('Median seconds per alert (i7-8650U CPU)')
ax.set_ylabel('Recall')
ax.set_title('Test Split: Recall vs. Latency')
fig.savefig('eval/results/speed_vs_recall.png', dpi=200, bbox_inches='tight')

# Noisy-rule tuning breakdown (Step 11.11)
df = systems['Full / gemma4:e4b (Winner)']
al = pd.read_json('data/alerts/all_alerts.jsonl', lines=True)[['alert_id', 'rule_title']]
df = df.merge(al, on='alert_id')
g = df.groupby('rule_title').apply(
    lambda x: pd.Series({
        'alerts': len(x),
        'false_escalations': int(((x.label == 'false_positive') & (x.decision == 'escalate')).sum()),
        'true_attacks': int((x.label == 'true_positive').sum()),
    })
)
print('\n=== TOP NOISY RULES (STEP 11.11) ===')
print(g.sort_values('false_escalations', ascending=False).head(10).to_string())
