import glob
import json
import sys

import pandas as pd

from eval.score import load, mcnemar, pr_auc, score, technique_ok

tag = sys.argv[1]
cfgs = [json.load(open(p, encoding='utf-8')) for p in glob.glob('eval/results/runs/*/config.json')]
cfgs = [c for c in cfgs if c.get('tag') == tag]
by = {}
for c in sorted(cfgs, key=lambda c: c['repeat']):
    by.setdefault(c['model'] + '@' + str(c['model_identity'].get('digest'))[:12], []).append(c)

rows, first = [], {}
for mid, cs in by.items():
    per, frames = [], []
    for c in cs:
        d = load(c['run_id'])
        s = score(d)
        s['pr_auc'] = pr_auc(d)
        s['missed_model_only'] = score(d, 'llm_only')['missed_attacks']
        per.append(s)
        frames.append(d)
    first[mid] = frames[0]
    pool = pd.concat(frames)
    warm = pool[~pool.cached.astype(bool)]
    tp = pool[pool.label == 'true_positive']
    mem = cs[0].get('memory') or {}
    mean = lambda k: sum(p[k] for p in per) / len(per)
    rows.append({
        'model_id': mid, 'quant': cs[0]['model_identity'].get('quantization'), 'repeats': len(cs),
        'n': per[0]['n'], 'missed_max': max(p['missed_attacks'] for p in per),
        'missed_model_only_max': max(p['missed_model_only'] for p in per),
        'recall': round(mean('recall'), 3), 'precision': round(mean('precision'), 3),
        'fpr': round(mean('fpr'), 3), 'f1': round(mean('f1'), 3), 'pr_auc': round(mean('pr_auc'), 3),
        'parse_fail': round(pool.parse_failed.mean(), 3), 'evidence_fail': round(1 - pool.evidence_valid.mean(), 3),
        'technique_match': round(sum(technique_ok(r.technique, r.true_technique) for r in tp.itertuples()) / max(len(tp), 1), 3),
        'p50_s': round(warm.wall_seconds.median(), 2), 'p95_s': round(warm.wall_seconds.quantile(0.95), 2),
        'max_s': round(warm.wall_seconds.max(), 2), 'tok_per_s': round(warm.generated_tokens_per_second.median(), 1),
        'gen_tokens': warm.generated_tokens.median(), 'mem_gb': round((mem.get('memory_bytes') or 0) / 2**30, 2),
        'vram_gb': round((mem.get('vram_bytes') or 0) / 2**30, 2),
    })

df = pd.DataFrame(rows)
df['eligible'] = df.missed_max == 0
df = df.sort_values(
    ['eligible', 'missed_max', 'recall', 'fpr', 'parse_fail', 'evidence_fail', 'technique_match', 'p50_s'],
    ascending=[False, True, False, True, True, True, False, True],
)
df.insert(0, 'rank', range(1, len(df) + 1))
df.to_csv('eval/model_bench/model_comparison.csv', index=False)
open('eval/model_bench/model_comparison.md', 'w', encoding='utf-8').write(df.to_markdown(index=False))
print(df.to_string(index=False))

ids = list(first)
for i in range(len(ids)):
    for j in range(i + 1, len(ids)):
        print('McNemar', ids[i], 'vs', ids[j], '(a-only-right, b-only-right, p):', mcnemar(first[ids[i]], first[ids[j]]))
