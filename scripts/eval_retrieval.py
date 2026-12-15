import sys
import time

import numpy as np
import pandas as pd

from triageforge.retrieval import Retriever, embed_texts

model = sys.argv[1] if len(sys.argv) > 1 else 'nomic-embed-text'
k = 3
R = Retriever.load(model)
meta, sims = R.meta, R.vecs @ R.vecs.T
rows = []
for i, m in enumerate(meta):
    nn = [j for j in np.argsort(-sims[i]) if meta[j]['alert_id'] != m['alert_id'] and meta[j]['group'] != m['group']][:k]
    labs = [meta[j]['label'] for j in nn]
    rows.append({'label': m['label'], 'found': len(nn), 'precision_at_k': np.mean([l == m['label'] for l in labs]) if nn else np.nan,
                 'same_technique': np.mean([meta[j]['true_technique'] == m['true_technique'] for j in nn]) if nn and m['label'] == 'true_positive' else np.nan,
                 'top_sim': sims[i][nn[0]] if nn else np.nan,
                 'misleading': (m['label'] == 'true_positive' and labs.count('false_positive') > len(labs) / 2) if nn else False,
                 'helpful_benign': (m['label'] == 'false_positive' and labs.count('false_positive') > len(labs) / 2) if nn else False})
df = pd.DataFrame(rows)
print(f'precision@{k} overall:', round(df.precision_at_k.mean(), 3))
print(df.groupby('label')[['precision_at_k', 'top_sim']].mean().round(3))
print('same-technique rate (true positives):', round(df.same_technique.mean(), 3))
print('attacks whose neighbors are mostly BENIGN (dangerous):', int(df.misleading.sum()))
print('benign alerts whose neighbors are mostly benign (helpful):', int(df.helpful_benign.sum()))
print('empty retrievals:', int((df.found == 0).sum()), '| low-similarity (<0.6, exploratory):', int((df.top_sim < 0.6).sum()))
t0 = time.perf_counter()
for _ in range(10):
    embed_texts([meta[0]['text']], model)
print('embedding latency per query (s):', round((time.perf_counter() - t0) / 10, 3))
